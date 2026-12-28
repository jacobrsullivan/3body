"""Round 4 design, scout "rule", step 2d: tables of the tolerance study of the recommended primary.

Reads results/130_round4_design/rule/tolerance_pu_per_orbit.csv (r4_tolerance_pu.py) and
second_code.csv (second_code.py); writes tolerance_pu_tables.md and tolerance_pu_summary.json.
Nothing is integrated. Differences are relative, |a / b - 1|.
"""
import json
import math

import numpy as np
import pandas as pd

import r4_data as D

ORDER = list(D.R3_SETS + D.DEV_SETS)
Q = ("rho_res", "E_perp", "P")


def rel(a, b):
    return np.abs(np.asarray(a, float) / np.asarray(b, float) - 1.0)


def dist(v):
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    return {"n": int(len(v)), "median": float(np.median(v)), "p90": float(np.percentile(v, 90)), "p99": float(np.percentile(v, 99)), "max": float(v.max())}


def e(v):
    return "0" if v == 0 else f"{v:.1e}"


def pc(v, nd=2):
    return f"{100 * v:.{nd}f} %"


def main():
    df = pd.read_csv(D.OUT / "tolerance_pu_per_orbit.csv")
    assert (df["status"] == "ok").all()
    df["set"] = pd.Categorical(df["set"], ORDER, ordered=True)
    S = {"orbits": int(len(df))}
    md = ["# Tolerance study of the recommended primary PU = min(rho_res, 1.41 / E_perp): tables\n",
          f"Built by `experiments/130_round4_design/rule/r4_tolerance_pu_summary.py`. {len(df)} in-scope development orbits. Differences are relative. Development data; no test.\n"]
    md.append("## 1. Same text, other code paths (256 directions per phase, seed 1)\n")
    md.append("| Variant | quantity | orbits | median | 90 % point | 99 % point | largest | orbits above 1e-6 | above 1e-4 |\n|---|---|---|---|---|---|---|---|---|")
    S["same_text"] = {}
    for label, cols in (("largest difference between the projector route and the three bases", ("svd", "qr", "fix")),
                        ("integrator tolerance 1e-15 in place of 1e-18", ("tol15",)), ("starting state changed by a relative 1e-13", ("pert",))):
        for q in Q:
            fin = np.isfinite(df[f"{q}_proj"])
            v = np.max([rel(df.loc[fin, f"{q}_{t}"], df.loc[fin, f"{q}_proj"]) for t in cols], axis=0)
            d = dist(v)
            d["above_1e-6"], d["above_1e-4"] = int((v > 1e-6).sum()), int((v > 1e-4).sum())
            S["same_text"][f"{cols[0]}_{q}"] = d
            md.append(f"| {label} | {q} | {d['n']} | {e(d['median'])} | {e(d['p90'])} | {e(d['p99'])} | {e(d['max'])} | {d['above_1e-6']} | {d['above_1e-4']} |")
    inf = int((~np.isfinite(df["rho_res_proj"])).sum())
    S["rho_res_infinite"] = inf
    S["weight_reaching_min"] = float(df["weight_reaching_a_line_proj"].min())
    S["weight_reaching_below_0.6"] = int((df["weight_reaching_a_line_proj"] < 0.6).sum())
    md.append(f"\nOrbits with rho_res infinite (rays of weight below 1/2 reach a line): {inf}. Smallest weight of rays that reach a line: {S['weight_reaching_min']:.3f}; "
              f"below 0.6 on {S['weight_reaching_below_0.6']} orbits. Orbits on which the cap binds: {int(df['cap_binds_proj'].sum())}.\n")
    sc = D.OUT / "second_code.csv"
    if sc.exists():
        s2 = pd.read_csv(sc)
        md.append(f"**The second code** (`second_code.py`: another integrator, another projector, the generator in Python whole numbers; {len(s2)} orbits, "
                  f"{int(s2.groupby('set').size().min())} to {int(s2.groupby('set').size().max())} per set), against the library:\n")
        md.append("| Quantity | orbits | median | 90 % point | largest | orbits above 1e-6 | above 1e-4 |\n|---|---|---|---|---|---|---|")
        S["second_code"] = {"orbits": int(len(s2)), "generator_largest_difference": float(s2["largest_difference_of_a_normal_number"].iloc[0]),
                            "generator_values": int(s2["values_compared"].iloc[0]), "seconds_median": float(s2["seconds"].median()), "seconds_max": float(s2["seconds"].max())}
        for q, lab in (("rho_geo", "rho_geo (round-3 form)"), ("E_perp", "E_perp"), ("P", "P3* (round-3 form)"), ("rho_res", "rho_res"), ("P_primary", "PU (recommended primary)")):
            v = np.abs(s2["rel_" + q].to_numpy(float))
            d = dist(v)
            d["above_1e-6"], d["above_1e-4"] = int((v > 1e-6).sum()), int((v > 1e-4).sum())
            S["second_code"][q] = d
            md.append(f"| {lab} | {d['n']} | {e(d['median'])} | {e(d['p90'])} | {e(d['max'])} | {d['above_1e-6']} | {d['above_1e-4']} |")
        md.append(f"\nThe {S['second_code']['generator_values']:,} normal numbers of the cloud from the whole-number generator of the second code differ from those of the library by at most "
                  f"{e(S['second_code']['generator_largest_difference'])}. Wall time of the second code per orbit: median {S['second_code']['seconds_median']:.0f} s, largest {S['second_code']['seconds_max']:.0f} s.\n")

    md.append("## 2. Own directions: other seeds\n")
    md.append("| Quantity | cloud | values | median | 90 % point | 99 % point | largest | orbits with a value above 1 % | above 2 % |\n|---|---|---|---|---|---|---|---|---|")
    S["sampling"] = {}
    for q in Q:
        fin = np.isfinite(df[f"{q}_proj"])
        vals = np.array([rel(df.loc[fin, f"{q}_s{s}"], df.loc[fin, f"{q}_proj"]) for s in (2, 3, 4, 5)])
        d = dist(vals.ravel())
        worst = vals.max(axis=0)
        d["orbits_above_1pc"], d["orbits_above_2pc"] = int((worst > 0.01).sum()), int((worst > 0.02).sum())
        S["sampling"][f"{q}_256"] = d
        md.append(f"| {q} | 256 per phase, seeds 2 to 5 against seed 1 | {d['n']} | {pc(d['median'])} | {pc(d['p90'])} | {pc(d['p99'])} | {pc(d['max'])} | {d['orbits_above_1pc']} | {d['orbits_above_2pc']} |")
    sub = df[df["P_n1024s1"].notna()]
    for q in Q:
        fin = np.isfinite(sub[f"{q}_n1024s1"])
        vals = np.array([rel(sub.loc[fin, f"{q}_n1024s{s}"], sub.loc[fin, f"{q}_n1024s1"]) for s in (2, 3)])
        d = dist(vals.ravel())
        worst = vals.max(axis=0)
        d["orbits_above_1pc"], d["orbits_above_2pc"] = int((worst > 0.01).sum()), int((worst > 0.02).sum())
        d["orbits"] = int(fin.sum())
        S["sampling"][f"{q}_1024"] = d
        md.append(f"| {q} | 1,024 per phase, seeds 2 and 3 against seed 1 ({int(fin.sum())} orbits) | {d['n']} | {pc(d['median'])} | {pc(d['p90'])} | {pc(d['p99'])} | {pc(d['max'])} | {d['orbits_above_1pc']} | {d['orbits_above_2pc']} |")
    v = rel(sub["P_n1024svd"], sub["P_n1024s1"])
    S["bases_1024"] = dist(v)
    v2 = rel(sub["P_proj"], sub["P_n1024s1"])
    S["registered_256_against_1024"] = dist(v2)
    md.append(f"\nAt 1,024 directions per phase the frozen SVD basis and the projector differ by at most {e(float(v.max()))} ({len(sub)} orbits). "
              f"The cloud of 256 per phase against the cloud of 1,024 per phase (seed 1 both; the first 256 directions of every phase are the same): median {pc(np.median(v2))}, "
              f"90 % point {pc(np.percentile(v2, 90))}, largest {pc(v2.max())}.\n")
    md.append("Per set, PU at 256 directions per phase: the largest of the four seed differences per orbit.\n")
    md.append("| Set | orbits | median | 90 % point | largest | orbits above 1 % |\n|---|---|---|---|---|---|")
    worst = np.max([rel(df[f"P_s{s}"], df["P_proj"]) for s in (2, 3, 4, 5)], axis=0)
    df["worst"] = worst
    S["sampling_per_set"] = {}
    for s, g in df.groupby("set", observed=True):
        d = dist(g["worst"])
        d["above_1pc"] = int((g["worst"] > 0.01).sum())
        S["sampling_per_set"][s] = d
        md.append(f"| {s} | {d['n']} | {pc(d['median'])} | {pc(d['p90'])} | {pc(d['max'])} | {d['above_1pc']} |")
    band = np.log(df["P_share_055_proj"] / df["P_share_045_proj"])
    fin = band[np.isfinite(band)]
    S["conditioning"] = {"median_factor": float(math.exp(np.median(fin))), "p90_factor": float(math.exp(np.percentile(fin, 90))), "p99_factor": float(math.exp(np.percentile(fin, 99))),
                         "max_factor": float(math.exp(fin.max())), "above_1.5": int((np.exp(band) > 1.5).sum()), "above_2": int((np.exp(band) > 2).sum()),
                         "not_finite": int((~np.isfinite(band)).sum())}
    c = S["conditioning"]
    md.append(f"\n**Conditioning.** PU read at the share 0.55 in place of 0.45 is larger by a factor with median {c['median_factor']:.3f}, 90 % point {c['p90_factor']:.3f}, "
              f"99 % point {c['p99_factor']:.3f}, largest {c['max_factor']:.3f}; above 1.5 on {c['above_1.5']} orbits, above 2 on {c['above_2']}, not finite on {c['not_finite']}.\n")
    md.append("| Set | orbits | factor between PU at share 0.55 and at share 0.45: median | largest | orbits above 1.5 |\n|---|---|---|---|---|")
    df["band"] = band
    for s, g in df.groupby("set", observed=True):
        b = g["band"][np.isfinite(g["band"])]
        md.append(f"| {s} | {len(g)} | {math.exp(b.median()):.3f} | {math.exp(b.max()):.3f} | {int((np.exp(g['band']) > 1.5).sum())} |")
    md.append("\n## 3. CPU time\n")
    S["cpu"] = {"total_256_median": float(df["cpu_total"].median()), "total_256_max": float(df["cpu_total"].max()),
                "cloud_1024_median": float(sub["cpu_cloud_1024"].median()), "cloud_1024_max": float(sub["cpu_cloud_1024"].max())}
    md.append(f"One orbit, one process, other jobs running beside it: the whole prediction at 256 directions per phase (one period, shape points, cloud, levels) takes a median of "
              f"{S['cpu']['total_256_median']:.2f} s (largest {S['cpu']['total_256_max']:.2f} s); the cloud and the levels at 1,024 directions per phase take a median of "
              f"{S['cpu']['cloud_1024_median']:.2f} s (largest {S['cpu']['cloud_1024_max']:.2f} s) in place of about a quarter of that.\n")
    (D.OUT / "tolerance_pu_tables.md").write_text("\n".join(md) + "\n")
    (D.OUT / "tolerance_pu_summary.json").write_text(json.dumps(S, indent=1) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
