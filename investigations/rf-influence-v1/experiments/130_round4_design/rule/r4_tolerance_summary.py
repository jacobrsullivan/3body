"""Round 4 design, scout "rule", step 2b: tables of the tolerance study.

Reads results/130_round4_design/rule/tolerance_per_orbit.csv (r4_tolerance.py) and writes
tolerance_tables.md and tolerance_summary.json beside it. Nothing is integrated.
All differences are relative: |a / b - 1|.
"""
import json
import math

import numpy as np
import pandas as pd

import r4_data as D

ORDER = list(D.R3_SETS + D.DEV_SETS)
Q = ("rho_geo", "E_perp", "P")


def rel(a, b):
    return np.abs(np.asarray(a, float) / np.asarray(b, float) - 1.0)


def dist(v):
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    if not len(v):
        return {"n": 0}
    return {"n": int(len(v)), "median": float(np.median(v)), "p90": float(np.percentile(v, 90)), "p99": float(np.percentile(v, 99)),
            "max": float(v.max())}


def e(v, nd=1):
    return "-" if v is None or not math.isfinite(v) else ("0" if v == 0 else f"{v:.{nd}e}")


def pc(v, nd=2):
    return "-" if v is None or not math.isfinite(v) else f"{100 * v:.{nd}f} %"


def row_dist(label, d, fmt=e):
    return f"| {label} | {d['n']} | {fmt(d['median'])} | {fmt(d['p90'])} | {fmt(d['p99'])} | {fmt(d['max'])} |"


def main():
    df = pd.read_csv(D.OUT / "tolerance_per_orbit.csv")
    assert (df["status"] == "ok").all(), "some orbits failed"
    df["set"] = pd.Categorical(df["set"], ORDER, ordered=True)
    S, md = {"orbits": int(len(df)), "per_set": df.groupby("set", observed=True).size().to_dict()}, []
    md.append("# Tolerance study of the round-4 radius: tables\n")
    md.append("Built by `experiments/130_round4_design/rule/r4_tolerance_summary.py` from `tolerance_per_orbit.csv`. "
              f"{len(df)} in-scope development orbits (per set: " + ", ".join(f"{k} {v}" for k, v in S["per_set"].items()) + "). "
              "Differences are relative, |a / b - 1|. Development data; no test.\n")

    # ---- 1. bases
    md.append("## 1. Four routes to the same directions (the registered cloud: 256 directions per phase, seed 1)\n")
    md.append("Largest difference, per orbit, between the projector route (no basis) and each of the three bases "
              "(frozen SVD basis of round 3; complete QR; fixed matrix projected).\n")
    md.append("| Quantity | orbits | median | 90 % point | 99 % point | largest |\n|---|---|---|---|---|---|")
    S["bases"] = {}
    for q in Q:
        worst = np.max([rel(df[f"{q}_{t}"], df[f"{q}_proj"]) for t in ("svd", "qr", "fix")], axis=0)
        S["bases"][q] = dist(worst)
        S["bases"][q]["orbits_above_1e-9"] = int((worst > 1e-9).sum())
        md.append(row_dist(q, S["bases"][q]))
    flips = int(sum((df[f"cap_binds_{t}"] != df["cap_binds_proj"]).sum() for t in ("svd", "qr", "fix")))
    S["bases"]["cap_binds_flag_changes"] = flips
    md.append(f"\nOrbits on which the flag 'the cap binds' differs between routes: {flips}.\n")

    # ---- 2. text
    md.append("## 2. What the text leaves open (projector route, registered cloud)\n")
    md.append("| Variant | quantity | orbits | median | 90 % point | 99 % point | largest | orbits above 1e-6 | above 1e-4 |\n|---|---|---|---|---|---|---|---|---|")
    S["text"] = {}
    names = {"tu": "phase times interpolated in units of time", "tol15": "integrator tolerance 1e-15 in place of 1e-18",
             "pert": "starting state changed by a relative 1e-13"}
    for t, label in names.items():
        S["text"][t] = {}
        for q in Q:
            v = rel(df[f"{q}_{t}"], df[f"{q}_proj"])
            d = dist(v)
            d["above_1e-6"], d["above_1e-4"] = int((v > 1e-6).sum()), int((v > 1e-4).sum())
            S["text"][t][q] = d
            md.append(f"| {label} | {q} | {d['n']} | {e(d['median'])} | {e(d['p90'])} | {e(d['p99'])} | {e(d['max'])} | {d['above_1e-6']} | {d['above_1e-4']} |")
    md.append("\nPer set, largest difference of P over the three variants:\n")
    md.append("| Set | orbits | phase times | integrator tolerance | state changed by 1e-13 |\n|---|---|---|---|---|")
    S["text_per_set"] = {}
    for s, g in df.groupby("set", observed=True):
        vals = [float(rel(g[f"P_{t}"], g["P_proj"]).max()) for t in names]
        S["text_per_set"][s] = vals
        md.append(f"| {s} | {len(g)} | {e(vals[0])} | {e(vals[1])} | {e(vals[2])} |")
    md.append("")

    # ---- 3. sampling
    md.append("## 3. Sampling: the registered cloud against clouds of other seeds\n")
    md.append("A code that draws its OWN uniform directions gets a number that differs from the registered one by the sampling error. "
              "Below: |P(seed s) / P(seed 1) - 1| for s = 2 to 5 at 256 directions per phase (four values per orbit), "
              "then the largest of the four per orbit.\n")
    S["sampling"] = {}
    md.append("| Quantity | values | median | 90 % point | 99 % point | largest | orbits with a value above 1 % | above 2 % | above 5 % |\n|---|---|---|---|---|---|---|---|---|")
    for q in Q + ("rho_first", "rho_cov"):
        allv = np.concatenate([rel(df[f"{q}_s{s}"], df[f"{q}_proj"]) for s in (2, 3, 4, 5)])
        worst = np.max([rel(df[f"{q}_s{s}"], df[f"{q}_proj"]) for s in (2, 3, 4, 5)], axis=0)
        d = dist(allv)
        d.update({"orbits_above_1pc": int((worst > 0.01).sum()), "orbits_above_2pc": int((worst > 0.02).sum()),
                  "orbits_above_5pc": int((worst > 0.05).sum()), "worst_per_orbit": dist(worst)})
        S["sampling"][q] = d
        md.append(f"| {q} | {d['n']} | {pc(d['median'])} | {pc(d['p90'])} | {pc(d['p99'])} | {pc(d['max'])} | {d['orbits_above_1pc']} | {d['orbits_above_2pc']} | {d['orbits_above_5pc']} |")
    md.append("\nPer set, P: the largest of the four differences per orbit.\n")
    md.append("| Set | orbits | median | 90 % point | largest | orbits above 1 % | above 2 % |\n|---|---|---|---|---|---|---|")
    S["sampling_per_set"] = {}
    worstP = np.max([rel(df[f"P_s{s}"], df["P_proj"]) for s in (2, 3, 4, 5)], axis=0)
    df["worstP"] = worstP
    for s, g in df.groupby("set", observed=True):
        d = dist(g["worstP"])
        d["above_1pc"], d["above_2pc"] = int((g["worstP"] > 0.01).sum()), int((g["worstP"] > 0.02).sum())
        S["sampling_per_set"][s] = d
        md.append(f"| {s} | {d['n']} | {pc(d['median'])} | {pc(d['p90'])} | {pc(d['max'])} | {d['above_1pc']} | {d['above_2pc']} |")
    # standard deviation over the five seeds
    logs = np.log(np.column_stack([df["P_proj"]] + [df[f"P_s{s}"] for s in (2, 3, 4, 5)]))
    sd = logs.std(axis=1, ddof=1)
    df["sdP"] = sd
    S["sampling"]["sd_of_ln_P_over_5_seeds"] = dist(sd)
    md.append(f"\nStandard deviation of ln P over the five seeds, per orbit: median {pc(np.median(sd))}, 90 % point {pc(np.percentile(sd, 90))}, "
              f"99 % point {pc(np.percentile(sd, 99))}, largest {pc(sd.max())}.\n")
    # conditioning: P read at the shares 0.55 and 0.45 in place of 0.50
    # (columns: rho_geo_lo / E_perp_lo are read at share 0.55, rho_geo_hi / E_perp_hi at share 0.45)
    p55 = np.minimum(df["rho_geo_lo"], 1.41 / df["E_perp_lo"])
    p45 = np.minimum(df["rho_geo_hi"], 1.41 / df["E_perp_hi"])
    band = np.log(p55 / p45)
    df["band"] = band
    ok = np.isfinite(band) & (sd > 0)
    rs = float(np.corrcoef(np.argsort(np.argsort(band[ok])), np.argsort(np.argsort(sd[ok])))[0, 1])
    S["conditioning"] = {"ln_ratio_P_at_share_055_over_045": dist(band), "rank_correlation_with_sd": rs,
                         "orbits_ratio_above_1.5": int((np.exp(band) > 1.5).sum()), "orbits_ratio_above_2": int((np.exp(band) > 2.0).sum()),
                         "orbits_not_finite": int((~np.isfinite(band)).sum()),
                         "weight_positive_level_min": float(df["weight_positive_level"].min()),
                         "orbits_weight_positive_below_0.6": int((df["weight_positive_level"] < 0.6).sum())}
    fin = band[np.isfinite(band)]
    md.append("**Conditioning.** P is a level that half of the rays reach. Read at the share 0.55 in place of 0.45 (the radius that 45 % of the rays have passed, "
              f"against the one that 55 % have passed), P is larger by a factor with median {math.exp(np.median(fin)):.3f}, 90 % point {math.exp(np.percentile(fin, 90)):.3f}, "
              f"99 % point {math.exp(np.percentile(fin, 99)):.3f}, largest {math.exp(fin.max()):.3f}; above 1.5 on {int((np.exp(band) > 1.5).sum())} orbits, above 2 on "
              f"{int((np.exp(band) > 2.0).sum())}, not finite (fewer than 55 % of the rays ever reach a line) on {int((~np.isfinite(band)).sum())}. "
              f"The smallest weight of rays that reach any line is {df['weight_positive_level'].min():.3f}; it is below 0.6 on {int((df['weight_positive_level'] < 0.6).sum())} orbits. "
              f"Rank correlation of this factor with the standard deviation over seeds: {rs:+.2f}.\n")
    md.append("| Factor between P read at share 0.55 and at share 0.45 | orbits | median sd of ln P over seeds | largest of the four seed differences: median | largest |\n|---|---|---|---|---|")
    S["conditioning"]["by_band"] = []
    edges = [1.0, 1.1, 1.2, 1.3, 1.5, 2.0, np.inf]
    for lo, hi in zip(edges[:-1], edges[1:]):
        g = df[(np.exp(df["band"]) >= lo) & (np.exp(df["band"]) < hi)]
        if len(g):
            S["conditioning"]["by_band"].append({"from": lo, "to": hi if math.isfinite(hi) else None, "orbits": int(len(g)),
                                                 "median_sd": float(g["sdP"].median()), "median_worst": float(g["worstP"].median()), "max_worst": float(g["worstP"].max())})
            md.append(f"| {lo:g} to {hi:g} | {len(g)} | {pc(g['sdP'].median())} | {pc(g['worstP'].median())} | {pc(g['worstP'].max())} |")
    md.append("")
    # n scan
    sub = df[df["P_n64s1"].notna()]
    md.append(f"**Number of directions per phase** ({len(sub)} orbits: the first 20 in-scope orbits of every set, or all when fewer). "
              "Two seeds at each size; the root mean square of ln(P seed 1 / P seed 2), divided by the root of 2, estimates the sampling error of one cloud.\n")
    md.append("| Directions per phase | rays | rms sampling error of ln P | of ln rho_geo | of ln E_perp | largest |P seed 1 / P seed 2 - 1| | orbits above 1 % |\n|---|---|---|---|---|---|---|")
    S["n_scan"] = {}
    for n, c1, c2 in ((64, "n64s1", "n64s2"), (256, "proj", "s2"), (1024, "n1024s1", "n1024s2")):
        r = {}
        for q in Q:
            d = np.log(sub[f"{q}_{c1}"] / sub[f"{q}_{c2}"])
            r[q] = float(np.sqrt(np.mean(d ** 2)) / math.sqrt(2))
        dP = rel(sub[f"P_{c1}"], sub[f"P_{c2}"])
        r["max_P"], r["above_1pc"] = float(dP.max()), int((dP > 0.01).sum())
        S["n_scan"][n] = r
        md.append(f"| {n} | {n * 2048:,} | {pc(r['P'], 3)} | {pc(r['rho_geo'], 3)} | {pc(r['E_perp'], 3)} | {pc(r['max_P'])} | {r['above_1pc']} |")
    # distance of the registered cloud from the mean of the two 1,024 clouds
    ref = np.exp(0.5 * (np.log(sub["P_n1024s1"]) + np.log(sub["P_n1024s2"])))
    dref = rel(sub["P_proj"], ref)
    S["n_scan"]["registered_against_mean_of_two_1024_clouds"] = dist(dref)
    md.append(f"\nRegistered cloud (256, seed 1) against the mean of the two clouds of 1,024 directions per phase: median {pc(np.median(dref))}, "
              f"90 % point {pc(np.percentile(dref, 90))}, largest {pc(dref.max())} ({len(sub)} orbits).\n")

    # ---- 4. the round-3 construction in three bases
    md.append("## 4. For contrast: the round-3 construction (the same directions at every phase, fixed in basis coordinates) read in three bases\n")
    md.append("| Cloud | basis against the frozen SVD basis | quantity | median | 90 % point | 99 % point | largest | orbits above 5 % | above 10 % |\n|---|---|---|---|---|---|---|---|---|")
    S["round3_construction"] = {}
    for name, label in (("r3", "128 directions, every second phase (registered P)"), ("r3d", "512 directions, every phase (dense reading)")):
        for t, tl in (("qr", "complete QR"), ("fix", "fixed matrix projected")):
            for q in ("rho_geo", "E_perp", "P"):
                v = rel(df[f"{name}_{q}_{t}"], df[f"{name}_{q}_svd"])
                d = dist(v)
                d["above_5pc"], d["above_10pc"] = int((v > 0.05).sum()), int((v > 0.10).sum())
                S["round3_construction"][f"{name}_{t}_{q}"] = d
                md.append(f"| {label} | {tl} | {q} | {pc(d['median'])} | {pc(d['p90'])} | {pc(d['p99'])} | {pc(d['max'])} | {d['above_5pc']} | {d['above_10pc']} |")
    chk = rel(df["r3_P_svd"], df["reg_P"])
    S["round3_construction"]["reproduction_of_registered_P_max"] = float(np.nanmax(chk))
    r3only = df[df["set"].isin(D.R3_SETS)]
    chk_d = rel(r3only["r3d_P_svd"], r3only["reg_P_dense"])
    S["round3_construction"]["reproduction_of_registered_P_dense_max"] = float(np.nanmax(chk_d))
    md.append(f"\nCheck of this code: with the frozen basis and the registered cloud it returns the stored P of all {len(df)} orbits to {e(float(np.nanmax(chk)))} "
              f"(the stored dense reading of the 512 round-3 orbits to {e(float(np.nanmax(chk_d)))}).\n")

    # ---- 5. new against registered
    md.append("## 5. The round-4 number against the registered numbers of round 3\n")
    md.append("log10(new / registered), per set. 'Dense' is the registered dense reading (512 directions on all phases; stored for the six round-3 sets).\n")
    md.append("| Set | orbits | P new / registered P: median | 16 % to 84 % | largest in size | orbits outside 5 % | P new / P_dense: median | 16 % to 84 % | largest in size | rho_geo new / registered: median | E_perp new / registered: median | cap binds: registered, new |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
    S["new_vs_registered"] = {}
    for s, g in df.groupby("set", observed=True):
        a = np.log10(g["P_proj"] / g["reg_P"])
        r = {"orbits": int(len(g)), "median": float(a.median()), "p16": float(np.percentile(a, 16)), "p84": float(np.percentile(a, 84)),
             "largest": float(a.iloc[int(np.argmax(np.abs(a.to_numpy())))]), "outside_5pc": int((rel(g["P_proj"], g["reg_P"]) > 0.05).sum()),
             "rho_geo_median": float(np.log10(g["rho_geo_proj"] / g["reg_rho_geo"]).median()),
             "E_perp_median": float(np.log10(g["E_perp_proj"] / g["reg_E_perp"]).median()),
             "cap_binds_registered": int((1.41 / g["reg_E_perp"] < g["reg_rho_geo"]).sum()), "cap_binds_new": int(g["cap_binds_proj"].sum())}
        cell = "- | - | -"
        if g["reg_P_dense"].notna().all():
            b = np.log10(g["P_proj"] / g["reg_P_dense"])
            r.update({"dense_median": float(b.median()), "dense_p16": float(np.percentile(b, 16)), "dense_p84": float(np.percentile(b, 84)),
                      "dense_largest": float(b.iloc[int(np.argmax(np.abs(b.to_numpy())))]),
                      "dense_rms": float(np.sqrt(np.mean(b ** 2))), "reg_vs_dense_rms": float(np.sqrt(np.mean(np.log10(g["reg_P"] / g["reg_P_dense"]) ** 2)))})
            cell = f"{r['dense_median']:+.4f} | {r['dense_p16']:+.4f} to {r['dense_p84']:+.4f} | {r['dense_largest']:+.4f}"
        S["new_vs_registered"][s] = r
        md.append(f"| {s} | {r['orbits']} | {r['median']:+.4f} | {r['p16']:+.4f} to {r['p84']:+.4f} | {r['largest']:+.4f} ({100 * (10 ** r['largest'] - 1):+.1f} %) | {r['outside_5pc']} | "
                  f"{cell} | {r['rho_geo_median']:+.4f} | {r['E_perp_median']:+.4f} | {r['cap_binds_registered']}, {r['cap_binds_new']} |")
    allrel = rel(df["P_proj"], df["reg_P"])
    S["new_vs_registered"]["all"] = {"above_1pc": int((allrel > 0.01).sum()), "above_5pc": int((allrel > 0.05).sum()), "above_10pc": int((allrel > 0.10).sum()),
                                     "max": float(allrel.max()), "median": float(np.median(allrel))}
    md.append(f"\nOver all {len(df)} orbits the new P differs from the registered P by more than 1 % on {int((allrel > 0.01).sum())}, by more than 5 % on "
              f"{int((allrel > 0.05).sum())}, by more than 10 % on {int((allrel > 0.10).sum())}; median size {pc(np.median(allrel))}, largest {pc(allrel.max())}.\n")
    md.append("Root mean square of log10 of the ratio, the six round-3 sets: new against dense, and registered against dense.\n")
    md.append("| Set | new P against P_dense | registered P against P_dense |\n|---|---|---|")
    for s in D.R3_SETS:
        r = S["new_vs_registered"][s]
        md.append(f"| {s} | {r['dense_rms']:.4f} | {r['reg_vs_dense_rms']:.4f} |")
    md.append("")

    # ---- 6. cost
    md.append("## 6. CPU time of the prediction (one process, this machine, other jobs running beside it)\n")
    md.append("| Step | median seconds per orbit | largest |\n|---|---|---|")
    S["cpu"] = {}
    for c, label in (("cpu_phase_data", "one period: 32,768 steps, then states and flow at 2,048 phases"), ("cpu_hull", "shape points and their hull"),
                     ("cpu_cloud", "directions and mode squares, 524,288 rays"), ("cpu_radii", "levels: rho_geo, rho_first, rho_cov, E_perp, each at three shares")):
        S["cpu"][c] = {"median": float(df[c].median()), "max": float(df[c].max())}
        md.append(f"| {label} | {df[c].median():.2f} | {df[c].max():.2f} |")
    tot = df[["cpu_phase_data", "cpu_hull", "cpu_cloud", "cpu_radii"]].sum(axis=1)
    S["cpu"]["total"] = {"median": float(tot.median()), "max": float(tot.max()), "sum": float(tot.sum())}
    md.append(f"| total | {tot.median():.2f} | {tot.max():.2f} |\n")
    md.append(f"Hull vertices per orbit: median {int(df['hull_vertices'].median())}, largest {int(df['hull_vertices'].max())}. Largest eigenvalue miss: {e(float(df['eig_miss'].max()))}.\n")

    (D.OUT / "tolerance_tables.md").write_text("\n".join(md) + "\n")
    (D.OUT / "tolerance_summary.json").write_text(json.dumps(S, indent=1, default=str) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
