"""h02: shares against the horizon, losses per step, and the causes of the losses.

DEVELOPMENT DATA ONLY; no integration. Reads results/006_horizon/neighbours_long.csv (h01) and
the development table. Writes, under results/006_horizon/:

  share_by_distance.csv     per orbit-run and distance: neighbours and regular neighbours at
                            every horizon stored (the share curve against the horizon)
  orbit_horizon.csv         per orbit-run: rho_50 on the planned distances at every horizon (formed
                            here from the counts, compared with the stored value), regular counts,
                            net losses per step, by place of the distance
  pooled_share_by_place.csv pooled share at every horizon by place (four bands of campaign 1 and
                            bins of 0.125 decades of distance / rho_50), per pool
  loss_steps.csv            per pool and step: regular at the start, lost, gained, net, and the
                            label of the lost neighbours at the end of the step
  causes.csv                per pool: what became of every neighbour that was regular at 2,000 periods
  lyapunov_times.csv        for the lost neighbours that became "chaotic": horizon of detection and
                            the Lyapunov time read from MEGNO at the last horizon stored
  label_horizon_terms.csv   the horizon-dependent terms of label v2 per horizon: energy error,
                            MEGNO of the regular neighbours, the "near" ratio, the span
  h02_summary.json          the numbers quoted in REPORT.md

Pools: "R4" (48 orbits of N2 and N3: campaign 1's round-4 horizon part); "pool32" (the 67
distinct orbits followed to 32,000 periods: R4, experiment 130, rehearsal, duplicates dropped);
"pool8" (pool32 and the round-3 second measurement to 8,000 periods, duplicates dropped; 108
orbits, of which 32 are out-of-scope short-horizon orbits of set D).
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import hlib as H

HZ = list(H.HORIZONS)
DOUBLINGS = list(zip(HZ[:-1], HZ[1:]))
FOURFOLD = [(2000, 8000), (8000, 32000)]
RNG_SEED = 20261228


def pools(d):
    nd = d[~d.dup]
    return {
        "R4": d[d.run == "R4"],
        "R4_N2": d[(d.run == "R4") & (d.set == "N2")],
        "R4_N3": d[(d.run == "R4") & (d.set == "N3")],
        "E130": d[d.run == "E130"],
        "pool32": nd[nd.run.isin(["R4", "E130", "REH"])],
        "pool32_without_R4": nd[nd.run.isin(["E130", "REH"])],
        "R3_D_short_horizon": d[(d.run == "R3") & (d.set == "D")],
        "R3_U": d[(d.run == "R3") & (d.set == "U")],
        "pool8": nd,
    }


def step_table(x, a, b):
    ra, rb = x[f"reg_{a}"], x[f"reg_{b}"]
    ok = ra.notna() & rb.notna()
    x = x[ok]
    ra, rb = x[f"reg_{a}"].astype(bool), x[f"reg_{b}"].astype(bool)
    lost = x[ra & ~rb]
    gained = x[~ra & rb]
    out = {"n": len(x), "regular_at_start": int(ra.sum()), "lost": len(lost), "gained": len(gained),
           "net": len(lost) - len(gained)}
    for w in ("chaotic", "escape", "close", "unreliable", "regular_not_near", "steplimit", "fail"):
        out[f"lost_to_{w}"] = int((lost[f"label_{b}"] == w).sum())
    out["gained_from_chaotic"] = int((gained[f"label_{a}"] == "chaotic").sum())
    return out


def boot_ratio(x, n_boot=10000, seed=RNG_SEED):
    """Net losses 2k->8k and 8k->32k per orbit; ratio and percentile interval, orbits resampled."""
    g = x.groupby("uid")
    n1 = (g["reg_2000"].sum() - g["reg_8000"].sum()).to_numpy(float)
    n2 = (g["reg_8000"].sum() - g["reg_32000"].sum()).to_numpy(float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(n1), size=(n_boot, len(n1)))
    a, b = n1[idx].sum(1), n2[idx].sum(1)
    q = np.where(a > 0, b / np.where(a > 0, a, 1), np.nan)
    return {"orbits": len(n1), "net_2000_8000": float(n1.sum()), "net_8000_32000": float(n2.sum()),
            "ratio": float(n2.sum() / n1.sum()), "ci95": [float(np.nanpercentile(q, 2.5)), float(np.nanpercentile(q, 97.5))],
            "poisson_sd_of_log_ratio": float(np.sqrt(1 / n1.sum() + 1 / n2.sum())),
            "bootstrap_sd_of_log_ratio": float(np.nanstd(np.log(q[q > 0])))}


def main():
    d = H.load_neighbours()
    P = pools(d)
    S = {"banner": H.BANNER, "pools": {k: {"orbits": int(v.uid.nunique()), "neighbours": int(len(v))} for k, v in P.items()}}

    # ---------------- share curves against the horizon, per orbit-run and distance
    rows = []
    for (run, uid, rho), g in d.groupby(["run", "uid", "rho"], sort=True):
        r = {"run": run, "uid": uid, "set": g.set.iloc[0], "family_group": g.family_group.iloc[0], "dup": bool(g.dup.iloc[0]),
             "rho": rho, "rho_over_rho50_2000": g.x.iloc[0], "place": g.place.iloc[0], "n": len(g)}
        for h in HZ:
            r[f"n_regular_{h}"] = int(g[f"reg_{h}"].sum()) if g[f"reg_{h}"].notna().all() else ""
        rows.append(r)
    sc = pd.DataFrame(rows)
    sc.to_csv(H.OUT / "share_by_distance.csv", index=False)

    # ---------------- per orbit-run
    hz = pd.read_csv(H.DEV / "dev_horizon.csv")
    hz["run_short"] = hz["run"].map({v: k for k, v in H.RUN_NAME.items()})
    hz = hz.set_index(["run_short", "uid"])
    rows, cmp_n, cmp_bad, worst = [], 0, 0, 0.0
    for (run, uid), g in sc.groupby(["run", "uid"], sort=True):
        g = g.sort_values("rho")
        r = {"run": run, "uid": uid, "set": g.set.iloc[0], "family_group": g.family_group.iloc[0], "dup": bool(g.dup.iloc[0]),
             "n_distances": len(g), "n_neighbours": int(g.n.sum()), "rho50_main_2000": hz.loc[(run, uid), "rho50_main_2000"]}
        for h in HZ:
            if (g[f"n_regular_{h}"] == "").any():
                r[f"n_regular_{h}"] = r[f"rho50_{h}"] = r[f"code_{h}"] = ""
                continue
            cnt = g[f"n_regular_{h}"].astype(int)
            r[f"n_regular_{h}"] = int(cnt.sum())
            v, c = H.rho50_coded(g.rho.tolist(), (cnt / g.n).tolist())
            r[f"rho50_{h}"], r[f"code_{h}"] = v, c
            st, stc = hz.loc[(run, uid), f"rho50_{h}"], hz.loc[(run, uid), f"code_{h}"]
            if not pd.isna(st) and c == 0 and stc == 0:
                cmp_n += 1
                rel = abs(v / st - 1)
                worst = max(worst, rel)
                cmp_bad += int(rel > 1e-9)
            elif not pd.isna(stc) and int(stc) != c:
                cmp_bad += 1
        for pl, gg in g.groupby("place"):
            for h in HZ:
                key = f"n_regular_{h}_{pl[0]}"
                r[key] = int(gg[f"n_regular_{h}"].astype(int).sum()) if not (gg[f"n_regular_{h}"] == "").any() else ""
        for a, b in [(1000, 2000), (2000, 8000), (8000, 32000), (2000, 32000)]:
            ok = r.get(f"code_{a}") == 0 and r.get(f"code_{b}") == 0
            r[f"dlog_{a}_{b}"] = float(np.log10(r[f"rho50_{b}"] / r[f"rho50_{a}"])) if ok else ""
            r[f"net_{a}_{b}"] = r[f"n_regular_{a}"] - r[f"n_regular_{b}"] if r[f"n_regular_{a}"] != "" and r[f"n_regular_{b}"] != "" else ""
        rows.append(r)
    oh = pd.DataFrame(rows)
    oh.to_csv(H.OUT / "orbit_horizon.csv", index=False)
    S["rho50_formed_here_against_dev_horizon"] = {"compared": cmp_n, "differ": cmp_bad, "largest_relative_difference": worst}

    # ---------------- campaign 1's numbers, reproduced from the raw records
    r4 = oh[oh.run == "R4"]
    dl = r4["dlog_2000_32000"].astype(float)
    S["R4_as_campaign_1_formed_it"] = {
        "orbits": len(r4), "smaller": int((dl < 0).sum()), "equal": int((dl == 0).sum()), "larger": int((dl > 0).sum()),
        "median_dlog_2000_32000": float(dl.median()), "mean_dlog_2000_32000": float(dl.mean()),
        "median_dlog_N2": float(dl[r4.set == "N2"].median()), "median_dlog_N3": float(dl[r4.set == "N3"].median()),
        "mean_dlog_N2": float(dl[r4.set == "N2"].mean()), "mean_dlog_N3": float(dl[r4.set == "N3"].mean()),
        "orbits_beyond_0.10_dex": int((dl.abs() > 0.10).sum()),
        "ratio_H2": boot_ratio(P["R4"])}
    S["ratio_of_fourfold_steps"] = {k: boot_ratio(P[k]) for k in ("R4", "R4_N2", "R4_N3", "E130", "pool32_without_R4", "pool32")}

    # ---------------- pooled share by place
    rows = []
    bins = np.arange(-0.75, 0.5001 + 0.125, 0.125)
    for name in ("R4", "R4_N2", "R4_N3", "pool32", "pool32_without_R4", "pool8"):
        x = P[name]
        for pl, g in x.groupby("place"):
            r = {"pool": name, "band": pl, "orbits": g.uid.nunique(), "n": len(g)}
            for h in HZ:
                ok = g[f"reg_{h}"].notna()
                r[f"n_at_{h}"] = int(ok.sum())
                r[f"n_regular_{h}"] = int(g.loc[ok, f"reg_{h}"].sum())
            rows.append(r)
        lx = np.log10(x.x)
        for lo, hi in zip(bins[:-1], bins[1:]):
            g = x[(lx > lo - 1e-9) & (lx <= hi - 1e-9)]
            if not len(g):
                continue
            r = {"pool": name, "band": f"log10(rho/rho_50) in ({lo:+.3f}, {hi:+.3f}]", "orbits": g.uid.nunique(), "n": len(g)}
            for h in HZ:
                ok = g[f"reg_{h}"].notna()
                r[f"n_at_{h}"] = int(ok.sum())
                r[f"n_regular_{h}"] = int(g.loc[ok, f"reg_{h}"].sum())
            rows.append(r)
    pd.DataFrame(rows).to_csv(H.OUT / "pooled_share_by_place.csv", index=False)

    # ---------------- losses per step
    rows = []
    for name, x in P.items():
        for a, b in DOUBLINGS + FOURFOLD + [(2000, 32000)]:
            if x[f"reg_{a}"].isna().all() or x[f"reg_{b}"].isna().all():
                continue
            for pl in ["all"] + sorted(x.place.unique()):
                g = x if pl == "all" else x[x.place == pl]
                rows.append({"pool": name, "from": a, "to": b, "place": pl, **step_table(g, a, b)})
    ls = pd.DataFrame(rows)
    ls.to_csv(H.OUT / "loss_steps.csv", index=False)
    S["net_loss_per_doubling"] = {
        name: {f"{a}_{b}": int(ls[(ls.pool == name) & (ls["from"] == a) & (ls.to == b) & (ls.place == "all")].net.iloc[0])
               for a, b in DOUBLINGS if len(ls[(ls.pool == name) & (ls["from"] == a) & (ls.to == b)])}
        for name in P}
    S["net_loss_per_doubling_by_place_pool32"] = {
        pl: {f"{a}_{b}": int(ls[(ls.pool == "pool32") & (ls["from"] == a) & (ls.to == b) & (ls.place == pl)].net.iloc[0])
             for a, b in DOUBLINGS} for pl in sorted(P["pool32"].place.unique())}

    # ---------------- causes: every neighbour regular at 2,000 periods, followed to the last horizon
    rows, lyap = [], []
    for name in ("R4", "R4_N2", "R4_N3", "pool32", "pool32_without_R4"):
        x = P[name]
        x = x[x.reg_2000 == True]  # noqa: E712
        fate = []
        for _, r in x.iterrows():
            labs = [r[f"label_{h}"] for h in (4000, 8000, 16000, 32000)]
            if all(v == "regular_near" for v in labs):
                fate.append("regular at every horizon to 32,000")
                continue
            first = next(i for i, v in enumerate(labs) if v != "regular_near")
            h_first = (4000, 8000, 16000, 32000)[first]
            w = labs[first]
            end = labs[-1]
            if end == "regular_near":
                fate.append("lost and regular again at 32,000 (MEGNO back under 3)")
            elif w == "chaotic" and end == "chaotic":
                fate.append("MEGNO over 3 at a later horizon; reaches 32,000 periods")
            elif w == "chaotic" and end in ("escape", "close"):
                fate.append("MEGNO over 3 first, then escape or close approach before 32,000")
            elif w in ("escape", "close"):
                fate.append("escape or close approach after 2,000 periods with no earlier MEGNO reading over 3")
            else:
                fate.append(f"other: {w} then {end}")
            if w == "chaotic":
                # Lyapunov time from the time-averaged MEGNO at the last horizon alive:
                # <Y>(N) ~ N / (2 T_L) for chaotic motion (from memory, not checked against a source)
                last = max(h for h in (4000, 8000, 16000, 32000) if not pd.isna(r[f"megno_{h}"]))
                lyap.append({"pool": name, "uid": r.uid, "rho": r.rho, "k": r.k, "place": r.place,
                             "detected_at": h_first, "megno_at_detection": r[f"megno_{h_first}"],
                             "megno_before": r[f"megno_{h_first // 2}"], "last_horizon_alive": last,
                             "megno_last": r[f"megno_{last}"], "lyapunov_time_periods": last / (2 * r[f"megno_{last}"]),
                             "detected_over_lyapunov_time": h_first * 2 * r[f"megno_{last}"] / last})
        c = pd.Series(fate).value_counts()
        for k, v in c.items():
            rows.append({"pool": name, "regular_at_2000": len(x), "fate": k, "neighbours": int(v)})
    cz = pd.DataFrame(rows)
    cz.to_csv(H.OUT / "causes.csv", index=False)
    ly = pd.DataFrame(lyap)
    ly.to_csv(H.OUT / "lyapunov_times.csv", index=False)
    S["causes_regular_at_2000_followed_to_32000"] = {
        name: {r.fate: int(r.neighbours) for r in cz[cz.pool == name].itertuples()} for name in cz.pool.unique()}
    l32 = ly[ly.pool == "pool32"]
    S["lyapunov_time_of_the_lost_pool32"] = {
        "n": len(l32),
        "detected_over_lyapunov_time_quantiles_10_50_90": [float(v) for v in l32.detected_over_lyapunov_time.quantile([.1, .5, .9])],
        "by_detection_horizon_median_lyapunov_time": {int(k): float(v) for k, v in l32.groupby("detected_at").lyapunov_time_periods.median().items()},
        "by_detection_horizon_median_ratio": {int(k): float(v) for k, v in l32.groupby("detected_at").detected_over_lyapunov_time.median().items()},
        "by_detection_horizon_n": {int(k): int(v) for k, v in l32.groupby("detected_at").size().items()},
        "megno_at_32000_over_megno_at_16000_of_chaotic_alive_median": float(
            (P["pool32"][P["pool32"].label_32000 == "chaotic"].megno_32000 / P["pool32"][P["pool32"].label_32000 == "chaotic"].megno_16000).median())}

    # ---------------- the horizon-dependent terms of the label
    rows = []
    for name in ("R4", "pool32"):
        x = P[name]
        for h in HZ:
            g = x[x[f"label_{h}"].notna()]
            reg = g[g[f"label_{h}"] == "regular_near"]
            alive = g[g[f"megno_{h}"].notna()]
            ratio = (reg[f"exc_{h}"] / reg[f"lin_{h}"]).astype(float)
            rows.append({
                "pool": name, "horizon": h, "neighbours": len(g),
                "ended_before_horizon (escape, close)": int(g[f"label_{h}"].isin(["escape", "close", "steplimit", "fail"]).sum()),
                "label_unreliable (energy error over 1e-9)": int((g[f"label_{h}"] == "unreliable").sum()),
                "label_chaotic (MEGNO over 3)": int((g[f"label_{h}"] == "chaotic").sum()),
                "label_regular_not_near": int((g[f"label_{h}"] == "regular_not_near").sum()),
                "label_regular_near": len(reg),
                "largest_energy_error_of_a_regular_neighbour": float(reg[f"energy_{h}"].max()),
                "median_energy_error_of_regular_neighbours": float(reg[f"energy_{h}"].median()),
                "median_MEGNO_of_regular_neighbours": float(reg[f"megno_{h}"].median()),
                "regular_with_MEGNO_over_2.1": int((reg[f"megno_{h}"] > 2.1).sum()),
                "regular_with_MEGNO_over_2.5": int((reg[f"megno_{h}"] > 2.5).sum()),
                "regular_with_MEGNO_under_1.5": int((reg[f"megno_{h}"] < 1.5).sum()),
                "largest_excursion_over_linear_excursion_of_regular": float(ratio.max()),
                "regular_with_that_ratio_over_2": int((ratio > 2).sum()),
                "records_whose_span_is_not_the_horizon": int((alive[f"span_{h}"].dropna() != h).sum()),
            })
    pd.DataFrame(rows).to_csv(H.OUT / "label_horizon_terms.csv", index=False)

    # ---------------- inner region, as campaign 1 read it (H3) and per doubling
    inner = {}
    for name in ("R4", "pool32", "pool32_without_R4"):
        x = P[name]
        x = x[x.place.str.startswith("a")]
        inner[name] = {
            "neighbours": len(x), "regular_at_2000": int(x.reg_2000.sum()),
            "regular_at_2000_not_at_32000": int(((x.reg_2000 == True) & (x.reg_32000 == False)).sum()),  # noqa: E712
            "regular_at_8000_not_at_32000": int(((x.reg_8000 == True) & (x.reg_32000 == False)).sum()),  # noqa: E712
            "lowest_rho_over_rho50": float(x.x.min()),
            "net_per_doubling": [int(x[f"reg_{a}"].sum() - x[f"reg_{b}"].sum()) for a, b in DOUBLINGS]}
    S["inner_region_at_most_half_rho50"] = inner

    (H.OUT / "h02_summary.json").write_text(json.dumps(S, indent=1) + "\n")
    print(json.dumps(S, indent=1))


if __name__ == "__main__":
    main()
