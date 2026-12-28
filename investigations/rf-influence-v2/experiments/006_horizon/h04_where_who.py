"""h04: where the losses are (near the edge or spread; the inner region), which orbits lose
most, whether anything known at 2,000 periods predicts who loses, and a forward look from
MEGNO of the neighbours still regular at 32,000 periods.

DEVELOPMENT DATA ONLY; no integration. Reads neighbours_long.csv (h01), orbit_horizon.csv (h02)
and the development table. Writes, under results/006_horizon/:

  place_rates.csv          per pool and place band: regular at the start of every doubling, net
                           loss, rate; geometric ratio of the losses per doubling with an
                           interval (orbits resampled); deviance against a constant
  orbit_losses.csv         per orbit: net loss on the edge distances (0.5 to 2 x rho_50), exposure,
                           and the 14 features tried
  who_loses.csv            per target and feature: rank correlations and Poisson deviances in
                           sample and with whole family groups left out (two groupings)
  megno_forecast.csv       loss in the next doubling by band of MEGNO at the current horizon;
                           each horizon forecast from the bands of the horizon before; the forecast
                           for 32,000 to 64,000 periods
  h04_summary.json

Counted choices: 14 features, each tried once as a single-feature Poisson model, on 2 targets
(net loss 2,000 to 32,000 on 67 orbits; 2,000 to 8,000 on 108 orbits) = 28 fits and 2 null
models; 5 MEGNO bands fixed before looking at the forecast; 2 MEGNO thresholds (2.1, 2.5).
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import spearmanr

import hlib as H

HZ = list(H.HORIZONS)
DOUB = list(zip(HZ[:-1], HZ[1:]))
SEED = 20261228
MEGNO_BANDS = [(-np.inf, 1.9), (1.9, 2.05), (2.05, 2.2), (2.2, 2.5), (2.5, 3.0000001)]


def pdev(y, mu):
    y = np.clip(np.asarray(y, float), 0, None)
    mu = np.clip(np.asarray(mu, float), 1e-12, None)
    return float(2 * np.sum(np.where(y > 0, y * np.log(np.where(y > 0, y, 1) / mu), 0.0) - (y - mu)))


def poisson_fit(y, expo, z=None):
    """log rate = a (+ b z); returns (a, b)."""
    y = np.clip(np.asarray(y, float), 0, None)
    if z is None:
        return math_log(y.sum() / expo.sum()), 0.0
    z = np.asarray(z, float)

    def nll(p):
        mu = expo * np.exp(np.clip(p[0] + p[1] * z, -50, 50))
        return float(np.sum(mu - y * np.log(np.clip(mu, 1e-300, None))))
    a0 = math_log(max(y.sum(), 0.5) / expo.sum())
    r = minimize(nll, [a0, 0.0], method="BFGS")
    return float(r.x[0]), float(r.x[1])


def math_log(v):
    return float(np.log(max(v, 1e-12)))


def main():
    d = H.load_neighbours()
    nd = d[~d.dup]
    p32 = nd[nd.run.isin(["R4", "E130", "REH"])]
    S = {"banner": H.BANNER}
    rng = np.random.default_rng(SEED)

    # ------------------------------------------------------------ place bands: rates and their fall
    rows = []
    for name, x in (("pool32", p32), ("R4", d[d.run == "R4"]), ("pool32_without_R4", p32[p32.run != "R4"])):
        for pl in ["all"] + sorted(x.place.unique()) + ["edge: 0.5 to 2 x rho_50"]:
            if pl == "all":
                g = x
            elif pl.startswith("edge"):
                g = x[x.place.str[0].isin(["b", "c"])]
            else:
                g = x[x.place == pl]
            per = g.groupby("uid")[[f"reg_{h}" for h in HZ]].sum().to_numpy(float)
            tot = per.sum(0)
            net = tot[:-1] - tot[1:]

            def ratio(per_sub):
                t = per_sub.sum(0)
                n_ = t[1:-1] - t[2:]             # four doublings from 2,000
                if (n_ <= 0).any():
                    n_ = np.clip(n_, 0.5, None)
                return float(np.exp(np.polyfit(np.arange(4), np.log(n_), 1)[0]))
            idx = rng.integers(0, len(per), size=(2000, len(per)))
            rb = np.array([ratio(per[i]) for i in idx])
            r = {"pool": name, "place": pl, "orbits": len(per), "neighbours": len(g),
                 "lowest_rho_over_rho50": float(g.x.min()), "highest_rho_over_rho50": float(g.x.max())}
            for (a, b), n_, st in zip(DOUB, net, tot[:-1]):
                r[f"regular_at_{a}"] = int(st)
                r[f"net_loss_{a}_{b}"] = int(n_)
                r[f"rate_{a}_{b}"] = n_ / st if st else np.nan
            r["regular_at_2000_lost_by_32000_share"] = (tot[1] - tot[5]) / tot[1]
            r["ratio_of_successive_doublings_from_2000 (log-linear fit)"] = ratio(per)
            r["ratio_ci95_low"], r["ratio_ci95_high"] = np.percentile(rb, [2.5, 97.5])
            n4 = net[1:]
            r["deviance_against_a_constant_from_2000 (3 d.o.f.)"] = pdev(n4, np.full(4, max(n4.mean(), 1e-9)))
            rows.append(r)
    pr = pd.DataFrame(rows)
    pr.to_csv(H.OUT / "place_rates.csv", index=False)
    edge_share = {}
    for name in ("pool32", "R4"):
        t = pr[pr.pool == name].set_index("place")
        tot_loss = t.loc["all", "regular_at_2000"] - t.loc["all", "regular_at_32000"] if "regular_at_32000" in t else None
        loss = {pl: int(t.loc[pl, [f"net_loss_{a}_{b}" for a, b in DOUB[1:]]].sum()) for pl in t.index}
        edge_share[name] = {"net_loss_2000_32000_by_place": loss,
                            "share_of_the_loss_between_0.5_and_2_rho50": loss["edge: 0.5 to 2 x rho_50"] / loss["all"]}
    S["where"] = edge_share

    # ------------------------------------------------------------ per orbit: losses on the edge distances and features
    o = pd.read_csv(H.DEV / "dev_orbits.csv", low_memory=False).set_index("uid")
    e = nd[nd.place.str[0].isin(["b", "c"])]
    g = e.groupby(["run", "uid"])
    per = pd.DataFrame({
        "set": g.set.first(), "family_group": g.family_group.first(), "family_supergroup": g.family_supergroup.first(),
        "edge_neighbours": g.size(),
        "reg_1000": g.reg_1000.sum(), "reg_2000": g.reg_2000.sum(), "reg_8000": g.reg_8000.sum(),
        "reg_32000": g.reg_32000.sum(min_count=1)}).reset_index()
    per["net_2000_8000"] = per.reg_2000 - per.reg_8000
    per["net_2000_32000"] = per.reg_2000 - per.reg_32000
    per["has_32000"] = per.run.isin(["R4", "E130", "REH"])
    oo = o.loc[per.uid]
    with np.errstate(divide="ignore", invalid="ignore"):
        F = {
            "f01 log10 turns of the slower rhythm in 2,000 periods": np.log10(oo.turns_min_2000.to_numpy(float)),
            "f02 log10 rho_50 at 2,000 (measured)": np.log10(oo.rho50.to_numpy(float)),
            "f03 x_R = log10(rho_50 / P_R) (uses the measurement)": oo.x_R.to_numpy(float),
            "f04 log10 E_perp": np.log10(oo.E_perp.to_numpy(float)),
            "f05 cap is the predicted radius of form R (0/1)": oo.cap_binds_R.to_numpy(float),
            "f06 log10 distance to the nearest resonance of order at most 4 (delta4)": np.log10(oo.delta4.to_numpy(float)),
            "f07 log10 smallest distance of an angle from 0, 1/2, 1": np.log10(oo.angle_distance_min.to_numpy(float)),
            "f08 log10 mass share of the two lighter bodies": np.log10(1 - oo.heavy_share.to_numpy(float)),
            "f09 log10 scale-free period Tstar": np.log10(oo.Tstar.to_numpy(float)),
            "f10 log10 d_min / r_max": np.log10(oo.d_min.to_numpy(float) / oo.r_max.to_numpy(float)),
            "f11 log10 linear-stability margin": np.log10(oo.margin.to_numpy(float)),
            "f12 log10 kappa_exact": np.log10(oo.kappa_exact.to_numpy(float)),
            "f13 log10(rho_50 at 2,000 / rho_50 at 1,000), main run (measured)":
                np.where((oo.rho50_code.to_numpy(float) == 0) & (oo.rho50_half_code.to_numpy(float) == 0),
                         np.log10(oo.rho50.to_numpy(float) / oo.rho50_half.to_numpy(float)), np.nan),
            "f14 share of the edge neighbours regular at 1,000 and not at 2,000 (measured)":
                ((per.reg_1000 - per.reg_2000) / per.reg_1000.clip(lower=1)).to_numpy(float),
        }
    for k, v in F.items():
        per[k] = np.where(np.isfinite(v), v, np.nan)
    per.to_csv(H.OUT / "orbit_losses.csv", index=False)

    top = per[per.has_32000].assign(rate=lambda t: t.net_2000_32000 / t.reg_2000.clip(lower=1)).sort_values("net_2000_32000", ascending=False)
    S["who"] = {
        "orbits_with_32000": int(per.has_32000.sum()),
        "orbits_with_zero_net_loss_2000_32000_on_edge": int((top.net_2000_32000 <= 0).sum()),
        "share_of_the_edge_loss_in_the_top_10_orbits": float(top.net_2000_32000.head(10).sum() / top.net_2000_32000.sum()),
        "top_10": top.head(10)[["run", "uid", "family_group", "reg_2000", "net_2000_32000", "rate"]].to_dict("records"),
        "edge_loss_rate_2000_32000_by_family_group": {
            k: {"orbits": int(len(v)), "regular_at_2000": int(v.reg_2000.sum()), "net_loss": int(v.net_2000_32000.sum()),
                "rate": float(v.net_2000_32000.sum() / v.reg_2000.sum())} for k, v in per[per.has_32000].groupby("family_group")}}

    rows = []
    for target, sub in (("net loss 2,000 to 32,000 on the edge distances", per[per.has_32000]),
                        ("net loss 2,000 to 8,000 on the edge distances", per)):
        ycol = "net_2000_32000" if "32,000" in target else "net_2000_8000"
        sub = sub[sub.reg_2000 > 0]
        for grouping in ("family_group", "family_supergroup"):
            groups = sorted(sub[grouping].unique())
            for feat in [None] + list(F):
                s = sub if feat is None else sub[sub[feat].notna()]
                y, ex = s[ycol].to_numpy(float), s.reg_2000.to_numpy(float)
                z = None if feat is None else s[feat].to_numpy(float)
                a, b = poisson_fit(y, ex, z)
                mu_in = ex * np.exp(a + (b * z if z is not None else 0))
                # null on the same orbits
                a0, _ = poisson_fit(y, ex)
                dev_null_in = pdev(y, ex * np.exp(a0))
                dev_out = dev_null_out = 0.0
                n_scored = 0
                for gname in groups:
                    mk = (s[grouping] == gname).to_numpy()
                    if mk.sum() == 0 or (~mk).sum() < 3:
                        continue
                    ao, bo = poisson_fit(y[~mk], ex[~mk], None if z is None else z[~mk])
                    an, _ = poisson_fit(y[~mk], ex[~mk])
                    dev_out += pdev(y[mk], ex[mk] * np.exp(np.clip(ao + (bo * z[mk] if z is not None else 0), -50, 50)))
                    dev_null_out += pdev(y[mk], ex[mk] * np.exp(an))
                    n_scored += int(mk.sum())
                rate = y / ex
                r = {"target": target, "grouping": grouping, "groups": len(groups),
                     "feature": "null: one rate for all orbits" if feat is None else feat,
                     "orbits": len(s), "slope_b": b,
                     "deviance_in_sample": pdev(y, mu_in), "null_deviance_in_sample_same_orbits": dev_null_in,
                     "deviance_groups_left_out": dev_out, "null_deviance_groups_left_out_same_orbits": dev_null_out,
                     "left_out_gain_over_null (positive: better than null)": dev_null_out - dev_out}
                if feat is not None:
                    r["spearman_all_orbits"] = float(spearmanr(z, rate).statistic)
                    for gname in ("G08_quasi_satellite", "G09_resonant", "G02_case1", "G07_hier_pro"):
                        mk = (s.family_group == gname).to_numpy()
                        if mk.sum() >= 8 and np.nanstd(z[mk]) > 0:
                            r[f"spearman_within_{gname}"] = float(spearmanr(z[mk], rate[mk]).statistic)
                rows.append(r)
    wl = pd.DataFrame(rows)
    wl.to_csv(H.OUT / "who_loses.csv", index=False)

    # ------------------------------------------------------------ forward look: MEGNO of the neighbours still regular
    rows = []
    for name, x in (("pool32", p32), ("R4", d[d.run == "R4"])):
        cal = {}
        for a, b in DOUB:
            reg = x[x[f"reg_{a}"] == True]  # noqa: E712
            lost = reg[f"reg_{b}"] == False  # noqa: E712
            for lo, hi in MEGNO_BANDS:
                m = (reg[f"megno_{a}"] > lo) & (reg[f"megno_{a}"] <= hi)
                cal[(a, lo)] = (int(m.sum()), int((m & lost).sum()))
                rows.append({"pool": name, "kind": "observed", "from": a, "to": b, "megno_band": f"({lo}, {min(hi, 3.0)}]",
                             "regular_at_start": int(m.sum()), "lost_by_end": int((m & lost).sum())})
        # forecast every doubling from the band rates of the doubling before
        for (a0, b0), (a1, b1) in zip(DOUB[:-1], DOUB[1:]):
            pred = sum(cal[(a1, lo)][0] * (cal[(a0, lo)][1] / cal[(a0, lo)][0] if cal[(a0, lo)][0] else 0.0) for lo, _ in MEGNO_BANDS)
            obs = sum(cal[(a1, lo)][1] for lo, _ in MEGNO_BANDS)
            rows.append({"pool": name, "kind": "forecast from the bands of the doubling before", "from": a1, "to": b1,
                         "megno_band": "all", "forecast_lost": pred, "lost_by_end": obs})
        reg = x[x.reg_32000 == True]  # noqa: E712
        for (a0, b0) in DOUB:
            pred = 0.0
            for lo, hi in MEGNO_BANDS:
                m = int(((reg.megno_32000 > lo) & (reg.megno_32000 <= hi)).sum())
                pred += m * (cal[(a0, lo)][1] / cal[(a0, lo)][0] if cal[(a0, lo)][0] else 0.0)
            rows.append({"pool": name, "kind": f"forecast for 32,000 to 64,000 with the band rates of {a0} to {b0}", "from": 32000,
                         "to": 64000, "megno_band": "all", "forecast_lost": pred})
        for lo, hi in MEGNO_BANDS:
            rows.append({"pool": name, "kind": "regular at 32,000 by band", "from": 32000, "to": "", "megno_band": f"({lo}, {min(hi, 3.0)}]",
                         "regular_at_start": int(((reg.megno_32000 > lo) & (reg.megno_32000 <= hi)).sum())})
    mf = pd.DataFrame(rows)
    mf.to_csv(H.OUT / "megno_forecast.csv", index=False)
    S["megno_forecast"] = {
        name: {
            "gross_losses_observed_per_doubling": {f"{a}_{b}": int(mf[(mf.pool == name) & (mf.kind == "observed") & (mf["from"] == a)].lost_by_end.sum()) for a, b in DOUB},
            "forecast_from_the_doubling_before": {f"{int(r['from'])}_{int(r['to'])}": [round(float(r.forecast_lost), 1), int(r.lost_by_end)]
                                                  for _, r in mf[(mf.pool == name) & (mf.kind.str.startswith("forecast from"))].iterrows()},
            "forecast_32000_64000_by_calibration_step": {r.kind.split("rates of ")[1]: round(float(r.forecast_lost), 1)
                                                         for _, r in mf[(mf.pool == name) & (mf.kind.str.startswith("forecast for"))].iterrows()}}
        for name in ("pool32", "R4")}

    (H.OUT / "h04_summary.json").write_text(json.dumps(S, indent=1, default=str) + "\n")
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 60)
    pd.set_option("display.float_format", lambda v: f"{v:.4g}")
    print(pr.T.to_string())
    w = wl.copy()
    w["feature"] = w.feature.str[:44]
    print(w.drop(columns=["target"]).to_string())
    print(json.dumps(S, indent=1, default=str))


if __name__ == "__main__":
    main()
