"""h03: which simple laws for the cumulative net loss L(N) fit the horizons measured, and what
each predicts for 128,000 periods, 10^6 periods and the limit.

DEVELOPMENT DATA ONLY; no integration. Reads results/006_horizon/orbit_horizon.csv (h02).

Laws (expected cumulative net loss from N0 to N is c x (F(N) - F(N0)), c >= 0):
  A   constant per decade        F = log2 N                  no limit          0 shape parameters
  D   log-log                    F = ln ln N                 no limit          0
  C1  inverse logarithm          F = -1 / ln N               finite limit      0
  Ck  inverse power of ln N      F = -(ln N)^(-kappa)        finite limit      1 (kappa)
  B   power of N (= geometric fall per fourfold step, ratio q = 4^(-beta))
                                 F = -N^(-beta)              finite limit      1 (beta)
  F   power of N plus a floor    c x (-N^(-beta)) + b x log2 N   no limit when b > 0   2 (beta, b)
Fit: Poisson maximum likelihood on the net losses per doubling, summed over the orbits of a pool.
Intervals: orbits resampled (2,000 resamples), every law refitted in every resample.
Conversion to the radius: s = (mean over orbits of log10(rho_50 at 32,000 / rho_50 at 2,000)) /
(net loss from 2,000 to 32,000 per orbit), formed again in every resample; a law's extra loss per
orbit times s is its extra change of the mean log10 rho_50. This assumes that a lost neighbour
moves the radius as much after 32,000 periods as it did before (checked only inside 2,000 to
32,000: orbit_horizon and the summary key "dex_per_net_loss_per_orbit_by_horizon").

Leaving whole family groups out: the shape parameter of a law is fitted on the other groups and
scored on the left-out group by the multinomial deviance of that group's split of its own total
loss over the doublings (the scale of a group is never fitted from other groups). Laws with no
shape parameter have the same score in and out of sample.

Counted choices: 6 laws; 2 windows (from 1,000 and from 2,000 periods); 3 pools (pool32, R4,
pool32 without R4); 2 targets (net losses; mean log10 rho_50 directly, by least squares).

Writes laws_fit.csv, laws_predictions.csv, laws_leave_group_out.csv, laws_radius_direct.csv,
h03_summary.json.
"""
from __future__ import annotations

import json
import math

import numpy as np
import pandas as pd
from scipy.optimize import minimize, minimize_scalar

import hlib as H

HZ = np.array(H.HORIZONS, float)
N_BOOT = 2000
SEED = 20261228
TARGETS = (128000.0, 1.0e6)


# ----------------------------------------------------------------------------------- laws
def F_A(N, th=None):
    return np.log2(N)


def F_D(N, th=None):
    return np.log(np.log(N))


def F_C1(N, th=None):
    return -1.0 / np.log(N)


def F_Ck(N, kappa):
    return -np.log(N) ** (-kappa)


def F_B(N, beta):
    return -(N / 1000.0) ** (-beta)


LAWS = {  # name: (F, shape bounds or None, has a finite limit)
    "A constant per decade": (F_A, None, False),
    "D log-log": (F_D, None, False),
    "C1 inverse logarithm": (F_C1, None, True),
    "Ck inverse power of ln N": (F_Ck, (0.02, 40.0), True),
    "B power of N (geometric)": (F_B, (0.005, 6.0), True),
}


def deviance(d, e):
    d = np.clip(np.asarray(d, float), 0, None)
    e = np.clip(np.asarray(e, float), 1e-12, None)
    t = np.where(d > 0, d * np.log(np.where(d > 0, d, 1) / e), 0.0)
    return float(2 * np.sum(t - (d - e)))


def fit_law(name, d, Ns):
    """Poisson fit of one law to net losses d per step between successive horizons Ns."""
    F, bounds, _ = LAWS[name]
    d = np.asarray(d, float)

    def basis(th):
        f = F(Ns, th)
        return f[1:] - f[:-1]

    def dev(th):
        b = basis(th)
        c = max(d.sum(), 0.0) / b.sum()
        return deviance(d, c * b)

    th = None
    if bounds is not None:
        res = minimize_scalar(dev, bounds=bounds, method="bounded", options={"xatol": 1e-5})
        th = float(res.x)
    b = basis(th)
    c = max(d.sum(), 0.0) / b.sum()
    return {"shape": th, "c": float(c), "deviance": deviance(d, c * b), "expected": (c * b).tolist()}


def extra(name, fit, N_from, N_to):
    """Expected net loss between N_from and N_to (N_to may be inf for laws with a limit)."""
    F, _, lim = LAWS[name]
    if math.isinf(N_to):
        if not lim:
            return math.inf
        return fit["c"] * (0.0 - F(np.array([N_from]), fit["shape"])[0])
    f = F(np.array([N_from, N_to]), fit["shape"])
    return float(fit["c"] * (f[1] - f[0]))


def fit_floor(d, Ns):
    """Law F: c x (-(N/1000)^(-beta)) + b x log2 N. Returns best fit and the profile over b."""
    d = np.asarray(d, float)
    step = np.log2(Ns[1:] / Ns[:-1])

    def best_for_b(b):
        def dev(beta):
            bas = F_B(Ns, beta)
            bas = bas[1:] - bas[:-1]
            rest = max(d.sum() - b * step.sum(), 0.0)
            return deviance(d, rest / bas.sum() * bas + b * step)
        r = minimize_scalar(dev, bounds=(0.005, 6.0), method="bounded", options={"xatol": 1e-5})
        return float(r.fun), float(r.x)

    grid = np.linspace(0.0, d.sum() / step.sum(), 201)
    prof = np.array([best_for_b(b)[0] for b in grid])
    i = int(prof.argmin())
    ok = grid[prof <= prof.min() + 3.84]
    return {"b_best": float(grid[i]), "beta_at_best": best_for_b(grid[i])[1], "deviance": float(prof.min()),
            "b_profile_95_low": float(ok.min()), "b_profile_95_high": float(ok.max()),
            "deviance_at_b_0": float(prof[0])}


# ----------------------------------------------------------------------------------- data
def load():
    oh = pd.read_csv(H.OUT / "orbit_horizon.csv")
    hz = pd.read_csv(H.DEV / "dev_horizon.csv")
    hz["run_short"] = hz["run"].map({v: k for k, v in H.RUN_NAME.items()})
    oh = oh.merge(hz[["run_short", "uid", "rho50_2000", "code_2000"]].rename(
        columns={"rho50_2000": "rho50_2000_stored", "code_2000": "code_2000_stored"}),
        left_on=["run", "uid"], right_on=["run_short", "uid"], how="left", validate="1:1")
    o = pd.read_csv(H.DEV / "dev_orbits.csv", low_memory=False)[["uid", "family_supergroup"]]
    oh = oh.merge(o, on="uid", how="left", validate="m:1")
    oh = oh[(~oh.dup) & oh.run.isin(["R4", "E130", "REH"])].reset_index(drop=True)
    # one orbit of experiment 130 has its crossing above the planned distances at 2,000 periods;
    # campaign 1 read the next distance from the main records. Its stored value is used.
    oh["r2000"] = oh.rho50_2000_stored
    for h in (4000, 8000, 16000, 32000):
        oh[f"dl_{h}"] = np.log10(oh[f"rho50_{h}"].astype(float) / oh.r2000)
    return oh


def pool_frames(oh):
    return {"pool32": oh, "R4": oh[oh.run == "R4"].reset_index(drop=True),
            "pool32_without_R4": oh[oh.run != "R4"].reset_index(drop=True)}


def main():
    oh = load()
    S = {"banner": H.BANNER, "n_boot": N_BOOT, "seed": SEED,
         "counted_choices": {"laws": 6, "windows": 2, "pools": 3, "targets": 2,
                             "note": "plus the fixed-exponent form of note 12 of campaign 1, compared by hand in the report"}}
    fit_rows, pred_rows, logo_rows, rad_rows = [], [], [], []
    rng = np.random.default_rng(SEED)

    for pool, x in pool_frames(oh).items():
        C = x[[f"n_regular_{int(h)}" for h in HZ]].to_numpy(float)          # orbits x horizons
        DL = x[[f"dl_{h}" for h in (4000, 8000, 16000, 32000)]].to_numpy(float)
        n = len(x)
        S.setdefault("dex_per_net_loss_per_orbit_by_horizon", {})[pool] = {
            str(h): float(DL[:, i].mean() / ((C[:, 1] - C[:, 2 + i]).sum() / n)) for i, h in enumerate((4000, 8000, 16000, 32000))}
        S.setdefault("mean_dlog_from_2000", {})[pool] = {str(h): float(DL[:, i].mean()) for i, h in enumerate((4000, 8000, 16000, 32000))}
        S.setdefault("median_dlog_from_2000", {})[pool] = {str(h): float(np.median(DL[:, i])) for i, h in enumerate((4000, 8000, 16000, 32000))}
        idx = rng.integers(0, n, size=(N_BOOT, n))
        for start in (1000, 2000):
            j0 = list(HZ).index(start)
            Ns = HZ[j0:]

            def stats(Csub, DLsub):
                tot = Csub.sum(0)
                d = tot[j0:-1] - tot[j0 + 1:]
                m = len(Csub)
                net_2_32 = (tot[1] - tot[5]) / m
                s = DLsub[:, 3].mean() / net_2_32 if net_2_32 > 0 else np.nan
                out = {}
                for name in LAWS:
                    f = fit_law(name, d, Ns)
                    e128 = extra(name, f, 32000.0, TARGETS[0]) / m
                    e1e6 = extra(name, f, 32000.0, TARGETS[1]) / m
                    einf = extra(name, f, 32000.0, math.inf) / m
                    out[name] = (f, e128, e1e6, einf, s)
                return d, out

            d, base = stats(C, DL)
            dof_base = len(d) - 1
            boots = {name: [] for name in LAWS}
            for b in range(N_BOOT):
                _, o = stats(C[idx[b]], DL[idx[b]])
                for name in LAWS:
                    f, e128, e1e6, einf, s = o[name]
                    boots[name].append((f["shape"] if f["shape"] is not None else np.nan, e128, e1e6, einf, s,
                                        DL[idx[b]][:, 3].mean()))
            for name in LAWS:
                f, e128, e1e6, einf, s = base[name]
                bb = np.array(boots[name], float)
                dof = dof_base - (1 if LAWS[name][1] else 0)
                fit_rows.append({"pool": pool, "orbits": n, "window_from": start, "law": name,
                                 "net_losses_per_doubling": " ".join(str(int(v)) for v in d),
                                 "expected": " ".join(f"{v:.1f}" for v in f["expected"]),
                                 "shape": f["shape"], "shape_ci95_low": np.nanpercentile(bb[:, 0], 2.5) if LAWS[name][1] else "",
                                 "shape_ci95_high": np.nanpercentile(bb[:, 0], 97.5) if LAWS[name][1] else "",
                                 "ratio_per_fourfold_step_if_law_B": 4 ** (-f["shape"]) if name.startswith("B") else "",
                                 "deviance": f["deviance"], "degrees_of_freedom": dof})
                mean_dl_32 = float(DL[:, 3].mean())
                for label, e, col in (("128000", e128, 1), ("1000000", e1e6, 2), ("limit", einf, 3)):
                    with np.errstate(invalid="ignore"):
                        ex = bb[:, col] * bb[:, 4]            # extra dex after 32,000 in each resample
                        tot_b = ex + bb[:, 5]
                    fin = np.isfinite(ex)
                    pred_rows.append({
                        "pool": pool, "window_from": start, "law": name, "horizon": label,
                        "extra_net_loss_per_orbit_after_32000": e,
                        "extra_as_multiple_of_the_loss_2000_to_32000": e / ((C[:, 1] - C[:, 5]).sum() / n),
                        "dex_per_net_loss_per_orbit": s,
                        "extra_dlog_after_32000": e * s if math.isfinite(e) else -math.inf,
                        "extra_dlog_ci95_low": float(np.percentile(np.where(fin, ex, -np.inf), 2.5)),
                        "extra_dlog_ci95_high": float(np.percentile(np.where(fin, ex, -np.inf), 97.5)),
                        "total_dlog_from_2000": mean_dl_32 + e * s if math.isfinite(e) else -math.inf,
                        "total_dlog_ci95_low": float(np.percentile(np.where(fin, tot_b, -np.inf), 2.5)),
                        "total_dlog_ci95_high": float(np.percentile(np.where(fin, tot_b, -np.inf), 97.5)),
                        "factor_on_rho50_at_2000": 10 ** (mean_dl_32 + e * s) if math.isfinite(e) else 0.0,
                        "share_of_resamples_with_no_finite_value": float(1 - fin.mean())})
            # law F: floor
            fl = fit_floor(d, Ns)
            s_base = base["A constant per decade"][4]
            fl.update({"pool": pool, "window_from": start, "orbits": n,
                       "b_best_per_orbit_per_doubling": fl["b_best"] / n,
                       "b_high_per_orbit_per_doubling": fl["b_profile_95_high"] / n,
                       "dex_per_doubling_at_b_high": fl["b_profile_95_high"] / n * s_base,
                       "dex_per_decade_at_b_high": fl["b_profile_95_high"] / n * s_base * math.log2(10),
                       "dex_per_doubling_at_b_best": fl["b_best"] / n * s_base})
            S.setdefault("law_F_floor", []).append(fl)

            # ---- leaving whole family groups out (shape only; multinomial split of the group's total)
            for grouping in ("family_group", "family_supergroup"):
                groups = sorted(x[grouping].unique())
                for name in LAWS:
                    Ffun, bounds, _ = LAWS[name]
                    ins = fit_law(name, d, Ns)["shape"]
                    dev_in = dev_out = 0.0
                    shapes = []
                    for g in groups:
                        mk = (x[grouping] == g).to_numpy()
                        tg = C[mk].sum(0)
                        dg = tg[j0:-1] - tg[j0 + 1:]
                        to = C[~mk].sum(0)
                        do = to[j0:-1] - to[j0 + 1:]
                        th_out = fit_law(name, do, Ns)["shape"] if (bounds is not None and (~mk).any()) else None
                        shapes.append(th_out)
                        for th, which in ((ins, "in"), (th_out, "out")):
                            f = Ffun(Ns, th)
                            p = (f[1:] - f[:-1]) / (f[-1] - f[0])
                            dv = deviance(np.clip(dg, 0, None), max(dg.sum(), 0) * p)
                            if which == "in":
                                dev_in += dv
                            else:
                                dev_out += dv
                    logo_rows.append({"pool": pool, "window_from": start, "grouping": grouping, "n_groups": len(groups),
                                      "law": name, "deviance_in_sample_shape": dev_in, "deviance_shape_from_other_groups": dev_out,
                                      "degrees_of_freedom_about": len(groups) * (len(Ns) - 2),
                                      "shape_in_sample": ins,
                                      "shapes_from_other_groups_min": min([v for v in shapes if v is not None], default=""),
                                      "shapes_from_other_groups_max": max([v for v in shapes if v is not None], default="")})

        # ---- the radius directly: least squares on the mean change of log10 rho_50 per doubling from 2,000
        Ns = HZ[1:]
        def rad_fit(DLsub):
            cum = np.concatenate([[0.0], DLsub.mean(0)])
            y = cum[1:] - cum[:-1]                       # change per doubling (negative)
            out = {}
            for name in ("A constant per decade", "D log-log", "C1 inverse logarithm", "B power of N (geometric)"):
                Ffun, bounds, lim = LAWS[name]
                def sse(th):
                    f = Ffun(Ns, th)
                    b = f[1:] - f[:-1]
                    c = (y * b).sum() / (b * b).sum()
                    return ((y - c * b) ** 2).sum(), c
                th = None
                if bounds is not None:
                    th = float(minimize_scalar(lambda t: sse(t)[0], bounds=bounds, method="bounded").x)
                c = sse(th)[1]
                f = Ffun(np.array([32000.0, 128000.0, 1.0e6]), th)
                e_inf = c * (0.0 - f[0]) if lim else (-math.inf if c < 0 else math.inf)
                out[name] = (th, c * (f[1] - f[0]), c * (f[2] - f[0]), e_inf, math.sqrt(sse(th)[0] / len(y)))
            return y, out
        y, base = rad_fit(DL)
        bb = {k: [] for k in base}
        for b in range(N_BOOT):
            _, o = rad_fit(DL[idx[b]])
            for k in o:
                bb[k].append([np.nan if o[k][0] is None else o[k][0]] + list(o[k][1:4]))
        for k, v in base.items():
            arr = np.array(bb[k], float)
            row = {"pool": pool, "orbits": n, "law": k, "mean_change_per_doubling_from_2000": " ".join(f"{t:+.4f}" for t in y),
                   "shape": v[0], "rms_residual_dex": v[4]}
            for i, lab in ((1, "128000"), (2, "1000000"), (3, "limit")):
                row[f"extra_dlog_after_32000_at_{lab}"] = v[i]
                row[f"ci95_low_{lab}"] = float(np.percentile(arr[:, i], 2.5))
                row[f"ci95_high_{lab}"] = float(np.percentile(arr[:, i], 97.5))
            rad_rows.append(row)

    pd.DataFrame(fit_rows).to_csv(H.OUT / "laws_fit.csv", index=False)
    pd.DataFrame(pred_rows).to_csv(H.OUT / "laws_predictions.csv", index=False)
    pd.DataFrame(logo_rows).to_csv(H.OUT / "laws_leave_group_out.csv", index=False)
    pd.DataFrame(rad_rows).to_csv(H.OUT / "laws_radius_direct.csv", index=False)

    # ---- the last three doublings alone: can a constant be told from a fall?
    tail = {}
    for pool, x in pool_frames(oh).items():
        C = x[[f"n_regular_{int(h)}" for h in HZ]].to_numpy(float).sum(0)
        d = C[2:-1] - C[3:]              # 4k-8k, 8k-16k, 16k-32k
        e = np.full(3, d.mean())
        tail[pool] = {"net_losses_4000_to_32000_per_doubling": d.tolist(), "deviance_against_a_constant": deviance(d, e),
                      "degrees_of_freedom": 2}
    S["last_three_doublings_against_a_constant"] = tail
    # ---- only the three horizons that campaign 1 registered (2,000, 8,000, 32,000): two fourfold steps
    three = {}
    for pool, x in pool_frames(oh).items():
        C = x[[f"n_regular_{int(h)}" for h in HZ]].to_numpy(float).sum(0)
        d2 = np.array([C[1] - C[3], C[3] - C[5]])
        Ns3 = np.array([2000.0, 8000.0, 32000.0])
        r = {"net_losses_of_the_two_fourfold_steps": d2.tolist(), "ratio": float(d2[1] / d2[0])}
        for name in ("A constant per decade", "D log-log", "C1 inverse logarithm"):
            f = fit_law(name, d2, Ns3)
            r[name] = {"expected": f["expected"], "deviance_1_dof": f["deviance"], "ratio_the_law_expects": f["expected"][1] / f["expected"][0]}
        q = d2[1] / d2[0]
        r["B power of N (geometric)"] = {"fits_exactly": True, "beta": float(-np.log(q) / np.log(4)),
                                         "net_loss_left_after_32000_as_multiple_of_the_last_step": float(q / (1 - q)) if q < 1 else None}
        three[pool] = r
    S["three_horizons_only"] = three
    (H.OUT / "h03_summary.json").write_text(json.dumps(S, indent=1) + "\n")
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 40)
    print(pd.DataFrame(fit_rows).to_string())
    print(pd.DataFrame(pred_rows)[["pool", "window_from", "law", "horizon", "extra_as_multiple_of_the_loss_2000_to_32000",
                                   "extra_dlog_after_32000", "extra_dlog_ci95_low", "extra_dlog_ci95_high", "total_dlog_from_2000",
                                   "share_of_resamples_with_no_finite_value"]].to_string())
    print(pd.DataFrame(logo_rows).to_string())
    print(pd.DataFrame(rad_rows).to_string())
    print(json.dumps(S, indent=1))


if __name__ == "__main__":
    main()
