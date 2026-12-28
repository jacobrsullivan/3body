"""h05: the cheapest measurement that would tell "the losses go on falling (the radius
converges)" from "the losses stay at their last rate (a constant per decade)": costs from the
stored CPU times, expected counts under each law, and the expected width of the interval on the
ratio of successive losses, by simulation.

DEVELOPMENT DATA ONLY. NO INTEGRATION IS RUN: this script designs a measurement.

Reads neighbours_long.csv (h01), orbit_horizon.csv (h02). Uses the law fits of h03 (imported).
Writes design_costs.csv, design_expected_counts.csv, design_power.csv, h05_summary.json.

Cost model (stated, not measured): a neighbour that reached 32,000 periods costs 4 (16) times
its stored CPU when followed to 128,000 (512,000) periods; a neighbour that ended earlier costs
what it cost. End states were not stored by campaign 1, so an extension starts again from the
first period (this also repeats the labels to 32,000 periods as a check). The estimate is an
upper one: neighbours that end between 32,000 and the new horizon cost less.

Simulation: for a design, the net loss of orbit i in the new step(s) is drawn as Poisson with
mean (law's expected total) x w_i, w_i = the orbit's share of the pool's net loss from 2,000 to
32,000 periods (orbits with no loss get the share of half a neighbour). For designs on new orbits,
orbits are drawn with replacement from the pool with their stored counts. The statistic is
q3 = net loss(32,000 to 128,000) / net loss(8,000 to 32,000), with a 95 % interval from
resampling orbits (as campaign 1 formed its ratio), and Q16 = net loss(32,000 to 512,000) /
net loss(2,000 to 32,000) for the designs to 512,000 periods.
"""
from __future__ import annotations

import json
import math

import numpy as np
import pandas as pd

import hlib as H
import h03_laws as L

SEED = 20261228
N_SIM = 400
N_BOOT = 400
HZ = np.array(H.HORIZONS, float)


def cost_table(d):
    rows = []
    for name, x in (("R4 (48 orbits of N2 and N3)", d[d.run == "R4"]),
                    ("R4, N2 only (24)", d[(d.run == "R4") & (d.set == "N2")]),
                    ("R4, N3 only (24)", d[(d.run == "R4") & (d.set == "N3")]),
                    ("experiment 130 (16 orbits of the round-3 sets)", d[d.run == "E130"]),
                    ("pool32 (67 distinct orbits)", d[(~d.dup) & d.run.isin(["R4", "E130", "REH"])])):
        for zone, g in (("all planned distances", x),
                        ("distances above 0.5 x rho_50 only", x[x.place.str[0] != "a"]),
                        ("distances 0.5 to 2 x rho_50 only", x[x.place.str[0].isin(["b", "c"])]),
                        ("distances at most 0.5 x rho_50 only", x[x.place.str[0] == "a"])):
            alive = g.status_long == "completed"
            c = g.cpu_total.to_numpy(float)
            net2 = g.reg_2000.sum() - g.reg_32000.sum()
            net_last = g.reg_8000.sum() - g.reg_32000.sum()
            rows.append({
                "pool": name, "zone": zone, "orbits": g.uid.nunique(), "neighbours": len(g),
                "neighbours_reaching_32000": int(alive.sum()),
                "cpu_hours_stored_to_32000": c.sum() / 3600,
                "of_which_integration": g.cpu_integrate.sum() / 3600, "indicators": g.cpu_indicators.sum() / 3600,
                "linear_excursion": g.cpu_linear.sum() / 3600,
                "cpu_seconds_per_neighbour_reaching_32000": float(c[alive].mean()) if alive.any() else np.nan,
                "cpu_hours_per_orbit_to_32000": c.sum() / 3600 / g.uid.nunique(),
                "cpu_hours_to_128000_estimate": (4 * c[alive].sum() + c[~alive].sum()) / 3600,
                "cpu_hours_to_512000_estimate": (16 * c[alive].sum() + c[~alive].sum()) / 3600,
                "net_loss_2000_32000": int(net2), "net_loss_8000_32000": int(net_last),
                "net_loss_8000_32000_per_stored_cpu_hour": net_last / (c.sum() / 3600)})
    return pd.DataFrame(rows)


def expected_counts(C, n_orbits):
    """Expected net losses in 32k->128k and 128k->512k for the pool with summed counts C (6 horizons),
    under each law fitted to the doublings from 2,000 periods."""
    d = C[1:-1] - C[2:]
    Ns = HZ[1:]
    out = {}
    for name in L.LAWS:
        f = L.fit_law(name, d, Ns)
        out[name] = (L.extra(name, f, 32000.0, 128000.0), L.extra(name, f, 128000.0, 512000.0), f["shape"])
    last = (C[3] - C[5]) / 2.0                    # mean net loss per doubling from 8,000 to 32,000
    out["T constant per decade at the rate of 8,000 to 32,000"] = (2 * last, 2 * last, None)
    fl = L.fit_floor(d, Ns)
    b, beta = fl["b_best"], fl["beta_at_best"]
    bas = L.F_B(Ns, beta)
    c = max(d.sum() - b * 4, 0) / (bas[-1] - bas[0])
    fb = L.F_B(np.array([32000.0, 128000.0, 512000.0]), beta)
    out["F power of N plus a floor (best fit)"] = (c * (fb[1] - fb[0]) + 2 * b, c * (fb[2] - fb[1]) + 2 * b, beta)
    return out


def simulate(per, exp3, exp4, m, new_orbits, rng):
    """per: array orbits x (n1 = net 2k-8k, n2 = net 8k-32k). Returns arrays of q3, its interval,
    Q16 and its interval over N_SIM simulated measurements."""
    n = len(per)
    w = np.clip(per.sum(1), 0.5, None)
    w = w / w.sum()
    res = []
    for _ in range(N_SIM):
        if new_orbits:
            pick = rng.integers(0, n, m)
        else:
            pick = np.arange(n)
        n1, n2 = per[pick, 0], per[pick, 1]
        scale = len(pick) / n if new_orbits else 1.0
        ww = w[pick] / w[pick].sum()
        n3 = rng.poisson(exp3 * scale * ww)
        n4 = rng.poisson(exp4 * scale * ww)
        idx = rng.integers(0, len(pick), size=(N_BOOT, len(pick)))
        s1, s2, s3, s4 = n1[idx].sum(1), n2[idx].sum(1), n3[idx].sum(1), n4[idx].sum(1)
        with np.errstate(divide="ignore", invalid="ignore"):
            q3b = np.where(s2 > 0, s3 / np.where(s2 > 0, s2, 1), np.nan)
            q16b = np.where(s1 + s2 > 0, (s3 + s4) / np.where(s1 + s2 > 0, s1 + s2, 1), np.nan)
        res.append((n3.sum() / n2.sum(), np.nanpercentile(q3b, 2.5), np.nanpercentile(q3b, 97.5),
                    (n3.sum() + n4.sum()) / (n1.sum() + n2.sum()), np.nanpercentile(q16b, 2.5), np.nanpercentile(q16b, 97.5)))
    return np.array(res)


def main():
    d = H.load_neighbours()
    S = {"banner": H.BANNER, "no_integration_was_run": True, "n_sim": N_SIM, "n_boot": N_BOOT}
    ct = cost_table(d)
    ct.to_csv(H.OUT / "design_costs.csv", index=False)

    oh = L.load()
    pools = {"pool32 (67 orbits)": oh, "R4 (48 orbits)": oh[oh.run == "R4"].reset_index(drop=True)}
    rows, prow = [], []
    rng = np.random.default_rng(SEED)
    for pname, x in pools.items():
        C = x[[f"n_regular_{int(h)}" for h in HZ]].to_numpy(float)
        tot = C.sum(0)
        ex = expected_counts(tot, len(x))
        n1, n2 = tot[1] - tot[3], tot[3] - tot[5]
        for law, (e3, e4, shape) in ex.items():
            rows.append({"pool": pname, "law": law, "shape": shape, "net_loss_2000_8000_measured": n1, "net_loss_8000_32000_measured": n2,
                         "expected_net_loss_32000_128000": e3, "expected_net_loss_128000_512000": e4,
                         "expected_q3 = loss(32k-128k) / loss(8k-32k)": e3 / n2,
                         "expected_Q16 = loss(32k-512k) / loss(2k-32k)": (e3 + e4) / (n1 + n2),
                         "poisson_sd_of_log_q3": math.sqrt(1 / n2 + 1 / max(e3, 1e-9))})
        per = np.column_stack([C[:, 1] - C[:, 3], C[:, 3] - C[:, 5]])
        designs = [("the same orbits and neighbours, to 128,000 or 512,000 periods", len(x), False)]
        if pname.startswith("pool32"):
            designs += [("new orbits like the 67, drawn with replacement", m, True) for m in (67, 134, 268)]
        for dname, m, new in designs:
            sims = {law: simulate(per, e3, e4, m, new, rng) for law, (e3, e4, _) in ex.items()}
            for law, r in sims.items():
                prow.append({
                    "pool": pname, "design": dname, "orbits": m, "truth": law,
                    "median_q3": float(np.median(r[:, 0])),
                    "median_interval_low": float(np.median(r[:, 1])), "median_interval_high": float(np.median(r[:, 2])),
                    "median_width_factor (high / low)": float(np.median(r[:, 2] / np.clip(r[:, 1], 1e-9, None))),
                    "share_of_measurements_with_interval_below_1": float((r[:, 2] < 1).mean()),
                    "share_with_interval_above_0.6": float((r[:, 1] > 0.6).mean()),
                    "share_with_interval_holding_1": float(((r[:, 1] <= 1) & (r[:, 2] >= 1)).mean()),
                    "median_Q16": float(np.median(r[:, 3])),
                    "median_Q16_interval_low": float(np.median(r[:, 4])), "median_Q16_interval_high": float(np.median(r[:, 5])),
                    "share_with_Q16_interval_below_1": float((r[:, 5] < 1).mean()),
                    "share_with_Q16_interval_above_1": float((r[:, 4] > 1).mean())})
    ec = pd.DataFrame(rows)
    ec.to_csv(H.OUT / "design_expected_counts.csv", index=False)
    pw = pd.DataFrame(prow)
    pw.to_csv(H.OUT / "design_power.csv", index=False)

    # energy error budget of the label at longer horizons (growth read between 2,000 and 32,000)
    en = {}
    for name, x in (("R4", d[d.run == "R4"]), ("experiment 130, set A", d[(d.run == "E130") & (d.set == "A")]),
                    ("pool32", d[(~d.dup) & d.run.isin(["R4", "E130", "REH"])])):
        reg = x[x.reg_32000 == True]  # noqa: E712
        e2, e32 = reg.energy_2000.astype(float), reg.energy_32000.astype(float)
        slope = math.log(e32.median() / e2.median()) / math.log(16)
        en[name] = {"regular_at_32000": len(reg), "median_error_2000": float(e2.median()), "median_error_32000": float(e32.median()),
                    "largest_error_32000": float(e32.max()), "growth_exponent_of_the_median": slope,
                    "largest_error_at_128000_if_same_growth": float(e32.max() * 4 ** slope),
                    "largest_error_at_512000_if_same_growth": float(e32.max() * 16 ** slope), "label_limit": 1e-9}
    S["energy_error"] = en
    S["costs_key_rows"] = ct[ct.zone.isin(["all planned distances", "distances above 0.5 x rho_50 only"])].to_dict("records")
    (H.OUT / "h05_summary.json").write_text(json.dumps(S, indent=1, default=str) + "\n")
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 60)
    pd.set_option("display.float_format", lambda v: f"{v:.4g}")
    print(ct.to_string())
    print(ec.to_string())
    p = pw.copy()
    p["truth"] = p.truth.str[:26]
    p["design"] = p.design.str[:22]
    print(p.to_string())
    print(json.dumps(en, indent=1))


if __name__ == "__main__":
    main()
