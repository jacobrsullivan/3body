"""Experiment 083, part 2: the pipeline's own 64 neighbours at rho = 1e-4 of 13 orbits, run to
8,000 periods. Checks that the prefix reproduces the stored values, then reports the share of
"regular and near" neighbours and Y at horizons 1,000, 2,000, 4,000, 8,000 under the primary
label and with the departure bound off (and with the bounds 30 and 100, and the drift test).

The values at 2,000 periods are the pipeline's (confirmatory, reproduced here). Everything at
4,000 and 8,000 periods is EXPLORATORY: the protocol fixes N = 2,000.
Writes part2_summary.json, part2_tables.md, part2_orbits.csv, fig_part2_horizon.png.
"""
import csv
import json

import numpy as np

import remeasure_lib as rl
from remeasure_lib import nb, pl
import plot_style as ps
from plot_style import plt

HOR = (1000, 2000, 4000, 8000)
VARIANTS = ("primary", "departure_off", "departure_30", "departure_100", "with_drift")


def md(rows, header):
    def f(v):
        if v is None:
            return "-"
        if isinstance(v, float):
            return f"{v:.3g}"
        return str(v)
    return "\n".join(["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
                     + ["| " + " | ".join(f(v) for v in r) + " |" for r in rows])


def main():
    cfg = rl.cfg()
    sel = json.loads((rl.OUT / "selection.json").read_text())
    ids = [i for name in sel["part2"] for i in sel["part2"][name]]
    new = [r for r in pl.read_jsonl(rl.OUT / "part2_neighbours.jsonl") if r.get("status") != "error"]
    stored = {r["id"]: r for r in rl.stored_neighbours(ids) if r["rho_index"] == pl.y_index(cfg)}
    S = {"n_runs": len(new), "n_expected": 64 * len(ids), "orbits": {}}

    # ---- prefix check: every stored field that a longer run must reproduce ---------------------
    n_cmp = n_same = 0
    diffs = []
    for r in new:
        o = stored[r["id"]]
        same = all(r[k] == o[k] for k in ("phase", "excursion_first_period", "norm", "level_residual"))
        for h in ("1000", "2000"):
            a, b = r["horizons"].get(h), o["horizons"].get(h)
            same = same and (a is not None) and (b is not None) and a.get("alive") == b.get("alive")
            if a and b and a.get("alive") and b.get("alive"):
                same = same and all(a[k] == b[k] for k in ("megno", "excursion", "drift", "energy_err", "lnd"))
        n_cmp += 1
        n_same += bool(same)
        if not same:
            diffs.append(r["id"])
    lab_same = sum(nb.classify(r, 2000, pl.label_thresholds(cfg, v)) == nb.classify(stored[r["id"]], 2000, pl.label_thresholds(cfg, v))
                   for r in new for v in VARIANTS)
    S["prefix_check"] = {"runs_compared": n_cmp, "runs_bit_identical_up_to_2000": n_same, "ids_different": diffs[:20],
                         "labels_compared": n_cmp * len(VARIANTS), "labels_equal": int(lab_same),
                         "fields": "phase, norm, level_residual, excursion_first_period; at horizons 1,000 and 2,000: alive, "
                                   "megno, excursion, drift, energy_err, lnd"}

    by = {}
    for r in new:
        by.setdefault(r["orbit"], []).append(r)
    lin = {x["id"]: x for row in pl.read_jsonl(rl.OUT / "part2_linear.jsonl") if row.get("status") == "ok" for x in row["neighbours"]}
    rows_csv = []
    level = cfg["o3"]["y_share_level"]
    for name in sel["part2"]:
        for oid in sel["part2"][name]:
            rs = by.get(oid, [])
            if not rs:
                continue
            o = {"id": oid, "stratum": name, "margin": sel["orbits"][oid]["margin"], "n": len(rs), "labels": {}}
            for v in VARIANTS:
                thr = pl.label_thresholds(cfg, v)
                o["labels"][v] = {}
                for h in HOR:
                    labs = [nb.classify(r, h, thr) for r in rs]
                    k = labs.count("regular")
                    lo, hi = rl.clopper_pearson(k, len(rs))
                    o["labels"][v][str(h)] = {"regular": k, "share": k / len(rs), "cp95": [lo, hi], "Y": int(k / len(rs) >= level),
                                              "counts": {x: labs.count(x) for x in pl.LABELS if labs.count(x)}}
                fl = nb.flip_rate(rs, 2000, 8000, thr)
                o["labels"][v]["flips_2000_to_8000"] = fl
            # excursion and MEGNO of the neighbours alive at 8,000
            al = [r for r in rs if r["horizons"].get("8000", {}).get("alive")]
            if al:
                g = np.array([r["horizons"]["8000"]["excursion"] / r["horizons"]["2000"]["excursion"] for r in al])
                o["alive_8000"] = len(al)
                o["excursion_growth_2000_to_8000"] = {"median": float(np.median(g)), "q90": float(np.quantile(g, 0.9)), "max": float(g.max())}
                o["megno_median"] = {str(h): float(np.median([r["horizons"][str(h)]["megno"] for r in al])) for h in HOR}
                o["excursion_median_8000"] = float(np.median([r["horizons"]["8000"]["excursion"] for r in al]))
            o["status_8000"] = {s: sum(r["status"] == s for r in rs) for s in sorted(set(r["status"] for r in rs))}
            # EXPLORATORY: departed labels against the linear prediction (departure_linear_part2.py)
            thr_off = pl.label_thresholds(cfg, "departure_off")
            o["departed_vs_linear"] = {}
            for h in HOR:
                mr = [r for r in rs if nb.classify(r, h, thr_off) == "regular" and r["id"] in lin]
                Rm = np.array([nb.amplification(r, h) for r in mr])
                Rl = np.array([lin[r["id"]][f"lin_exc_{h}"] / lin[r["id"]]["lin_first"] for r in mr])
                o["departed_vs_linear"][str(h)] = {
                    "megno_regular": len(mr), "departed": int(np.sum(Rm > 10)), "departed_linear": int(np.sum(Rl > 10)),
                    "both": int(np.sum((Rm > 10) & (Rl > 10))),
                    "median_abs_log10_R_over_R_lin": float(np.median(np.abs(np.log10(Rm / Rl)))) if len(mr) else None,
                    "median_R": float(np.median(Rm)) if len(mr) else None, "max_R": float(Rm.max()) if len(mr) else None}
            S["orbits"][oid] = o
            rows_csv.append(o)

    # ---- totals ---------------------------------------------------------------------------------
    tot = {}
    for v in VARIANTS:
        tot[v] = {}
        for h in HOR:
            tot[v][str(h)] = {"Y1": sum(o["labels"][v][str(h)]["Y"] for o in rows_csv),
                              "regular": sum(o["labels"][v][str(h)]["regular"] for o in rows_csv),
                              "n": sum(o["n"] for o in rows_csv)}
        tot[v]["Y_changed_2000_to_8000"] = [o["id"] for o in rows_csv if o["labels"][v]["2000"]["Y"] != o["labels"][v]["8000"]["Y"]]
        tot[v]["Y_changed_2000_to_4000"] = [o["id"] for o in rows_csv if o["labels"][v]["2000"]["Y"] != o["labels"][v]["4000"]["Y"]]
        tot[v]["flips_2000_to_8000"] = {k: sum(o["labels"][v]["flips_2000_to_8000"][k] for o in rows_csv)
                                        for k in ("n", "flips", "regular_to_not", "not_to_regular")}
    # what the regular -> not flips become
    S["totals"] = tot
    for v in ("primary", "departure_off"):
        thr = pl.label_thresholds(cfg, v)
        became = {}
        for r in new:
            if nb.classify(r, 2000, thr) == "regular":
                b = nb.classify(r, 8000, thr)
                if b != "regular":
                    became[b] = became.get(b, 0) + 1
        S["totals"][v]["regular_at_2000_becomes_at_8000"] = became
    S["by_stratum"] = {}
    for name in sel["part2"]:
        os_ = [o for o in rows_csv if o["stratum"] == name]
        S["by_stratum"][name] = {v: {str(h): {"Y1": sum(o["labels"][v][str(h)]["Y"] for o in os_), "orbits": len(os_),
                                              "regular": sum(o["labels"][v][str(h)]["regular"] for o in os_),
                                              "n": sum(o["n"] for o in os_)} for h in HOR} for v in ("primary", "departure_off")}
    rl.write_json(rl.OUT / "part2_summary.json", S)

    with open(rl.OUT / "part2_orbits.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "stratum", "margin", "n"] + [f"{v}_regular_{h}" for v in VARIANTS for h in HOR]
                   + [f"{v}_Y_{h}" for v in VARIANTS for h in HOR])
        for o in rows_csv:
            w.writerow([o["id"], o["stratum"], o["margin"], o["n"]] + [o["labels"][v][str(h)]["regular"] for v in VARIANTS for h in HOR]
                       + [o["labels"][v][str(h)]["Y"] for v in VARIANTS for h in HOR])

    T = ["# Experiment 083, part 2: tables", "",
         f"Prefix check: {n_same} of {n_cmp} runs reproduce every stored value up to 2,000 periods bit for bit; "
         f"{lab_same} of {n_cmp * len(VARIANTS)} labels at 2,000 periods equal the pipeline's.", "",
         "## Regular-and-near neighbours of 64 at rho = 1e-4, and Y, by horizon (2,000 = the protocol's; 4,000 and 8,000 exploratory)", ""]
    hdr = ["stratum", "orbit", "margin"] + [f"primary {h}" for h in HOR] + ["Y primary " + "/".join(str(h) for h in HOR)] \
        + [f"bound off {h}" for h in HOR] + ["Y bound off " + "/".join(str(h) for h in HOR), "growth of excursion 2,000 -> 8,000 (median; max)",
                                               "median MEGNO 2,000 / 8,000"]
    body = []
    for o in rows_csv:
        g = o.get("excursion_growth_2000_to_8000")
        mm = o.get("megno_median")
        body.append([o["stratum"], o["id"].split(":")[-1], f"{o['margin']:+.2e}"]
                    + [o["labels"]["primary"][str(h)]["regular"] for h in HOR]
                    + ["/".join(str(o["labels"]["primary"][str(h)]["Y"]) for h in HOR)]
                    + [o["labels"]["departure_off"][str(h)]["regular"] for h in HOR]
                    + ["/".join(str(o["labels"]["departure_off"][str(h)]["Y"]) for h in HOR),
                       f"{g['median']:.3f}; {g['max']:.2f}" if g else "-", f"{mm['2000']:.2f} / {mm['8000']:.2f}" if mm else "-"])
    T.append(md(body, hdr))
    T += ["", "## Totals over the 13 orbits", ""]
    T.append(md([[v] + [f"{tot[v][str(h)]['regular']} / {tot[v][str(h)]['n']}" for h in HOR] + [tot[v][str(h)]["Y1"] for h in HOR]
                 + [len(tot[v]["Y_changed_2000_to_8000"]), tot[v]["flips_2000_to_8000"]["regular_to_not"],
                    tot[v]["flips_2000_to_8000"]["not_to_regular"]] for v in VARIANTS],
                ["label"] + [f"regular at {h}" for h in HOR] + [f"orbits with Y = 1 at {h}" for h in HOR]
                + ["orbits whose Y changes 2,000 -> 8,000", "neighbours regular -> not", "not -> regular"]))
    T += ["", "## Label counts per orbit, primary label", ""]
    T.append(md([[o["stratum"], o["id"].split(":")[-1]] + [json.dumps(o["labels"]["primary"][str(h)]["counts"]).replace('"', "") for h in HOR]
                 for o in rows_csv], ["stratum", "orbit"] + [f"N = {h}" for h in HOR]))
    T += ["", "## EXPLORATORY: departed neighbours among the MEGNO-regular ones, measured and predicted by the linearised flow", ""]
    T.append(md([[o["stratum"], o["id"].split(":")[-1]]
                 + [f"{d['departed']} / {d['departed_linear']} / {d['both']} of {d['megno_regular']}"
                    for d in (o["departed_vs_linear"][str(h)] for h in HOR)]
                 + [o["departed_vs_linear"]["8000"]["median_abs_log10_R_over_R_lin"], o["departed_vs_linear"]["2000"]["median_R"],
                    o["departed_vs_linear"]["8000"]["median_R"]] for o in rows_csv],
                ["stratum", "orbit"] + [f"N = {h}: measured / linear / both" for h in HOR]
                + ["median abs log10(R / R_lin) at 8,000", "median R at 2,000", "median R at 8,000"]))
    dv = {str(h): {k: int(sum(o["departed_vs_linear"][str(h)][k] for o in rows_csv)) for k in ("megno_regular", "departed", "departed_linear", "both")}
          for h in HOR}
    S["departed_vs_linear_totals"] = dv
    T += ["", "Totals: " + "; ".join(f"N = {h}: {dv[str(h)]['departed']} measured, {dv[str(h)]['departed_linear']} linear, "
                                      f"{dv[str(h)]['both']} both, of {dv[str(h)]['megno_regular']} MEGNO-regular" for h in HOR) + ".", ""]
    rl.write_json(rl.OUT / "part2_summary.json", S)
    (rl.OUT / "part2_tables.md").write_text("\n".join(T) + "\n")

    # ---- figure: small multiples by stratum, two labels ------------------------------------------
    names = list(sel["part2"])
    fig, axs = plt.subplots(2, len(names), figsize=(2.5 * len(names) + 0.6, 5.2), sharex=True, sharey=True, squeeze=False)
    for c, name in enumerate(names):
        for rrow, (v, title) in enumerate((("primary", "primary label (bound 10)"), ("departure_off", "departure bound off"))):
            ax = axs[rrow, c]
            for o in rows_csv:
                if o["stratum"] != name:
                    continue
                ax.plot(HOR, [o["labels"][v][str(h)]["share"] for h in HOR], color=ps.BLUE, marker="o", ms=4, lw=1.5, alpha=0.9)
            ax.axhline(level, color=ps.INK, lw=0.8)
            ax.axvline(2000, color=ps.INK2, lw=0.8, ls=":")
            ax.set(xscale="log", ylim=(-0.04, 1.04), xticks=list(HOR), xticklabels=[f"{h:,}" for h in HOR])
            ax.minorticks_off()
            if rrow == 0:
                ax.set_title(f"{name}")
            if c == 0:
                ax.set_ylabel(f"{title}\nshare regular of 64")
            if rrow == 1:
                ax.set_xlabel("horizon (periods)")
    fig.suptitle("Share of regular neighbours at rho = 1e-4 against the horizon; one line per orbit; horizontal line: Y level 0.9; "
                 "dotted: protocol horizon. Beyond 2,000: exploratory", fontsize=8.5, color=ps.INK2)
    ps.save(fig, rl.OUT / "fig_part2_horizon.png")
    print((rl.OUT / "part2_tables.md").read_text())


if __name__ == "__main__":
    main()
