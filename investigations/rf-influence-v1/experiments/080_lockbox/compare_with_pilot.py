"""Experiment 080, second check of the analysis code: the pilot's stored neighbour outputs
re-analysed with analyse_lockbox.py, next to the numbers of the pilot's own analysis.

    .env/bin/python experiments/080_lockbox/analyse_lockbox.py --config experiments/080_lockbox/config_lockbox.json \
        --run results/070_regular_pilot/liliao_large__roadmap_case2 --out results/080_lockbox_smoke/pilot_reanalysis
    .env/bin/python experiments/080_lockbox/compare_with_pilot.py

Reads results/070_regular_pilot/analysis/summary.json (the pilot's numbers) and
results/080_lockbox_smoke/pilot_reanalysis/summary.json; writes
results/080_lockbox_smoke/pilot_reanalysis/pilot_comparison.md and .json. Not part of the frozen run.

Which rows correspond: the pilot's primary label has the drift test ON; its row "drift test off
(MEGNO only)" is the label that PROTOCOL.md version 1.0 makes primary. So
  this code, label "with_drift"  <->  pilot, primary
  this code, label "primary"     <->  pilot, drift sensitivity "off (MEGNO only)" / target rho50_drift_off.
The pilot folder has 32 neighbours at rho = 1e-4 and a five-rung ladder; intervals differ in the
resampling (here inside margin strata; the pilot's H-graded resampled the family as one group)
and in the random stream.
"""
from __future__ import annotations

import json
import pathlib

import lockbox_lib as pl
from lockbox_lib import ROOT

FAM = "roadmap_case2"


def f(x, nd=3):
    return "-" if x is None else (f"{x:.{nd}f}" if isinstance(x, float) else str(x))


def ci(v):
    return "-" if not v or v[0] is None else f"[{v[0]:.2f}, {v[1]:.2f}]"


def tab(t):
    return f"{t['S1_Y1']} / {t['S1_Y0']} / {t['S0_Y1']} / {t['S0_Y0']}"


def main():
    pil = json.loads((ROOT / "results" / "070_regular_pilot" / "analysis" / "summary.json").read_text())
    new = json.loads((ROOT / "results" / "080_lockbox_smoke" / "pilot_reanalysis" / "summary.json").read_text())
    ph = pil["families"][FAM]["h_regular"]
    pg = pil["h_graded"][FAM]["rank"]
    rows_r, rows_g, out = [], [], {}
    for mine, text, pv in (("with_drift", "with the drift test (the pilot's primary)", ph["variants"]["primary"]),
                           ("primary", "without the drift test (PROTOCOL primary)", ph["drift_sensitivity"]["off (MEGNO only)"])):
        st = new["h_regular"][mine]["stats"]
        rows_r.append([text, tab(pv["table"]), tab(st["table"]), f(pv["balanced_accuracy"]), f(st["balanced_accuracy_equal_strata"]),
                       f(pv.get("balanced_accuracy_population_weighted")) + " " + ci(pv.get("balanced_accuracy_population_weighted_ci")),
                       f(st["balanced_accuracy_weighted"]) + " " + ci(st["balanced_accuracy_weighted_ci"]),
                       f(st["unstable_with_Y1"]["exact_upper_bound"]),
                       f(st["balanced_accuracy_weighted_lower_bound_of_the_bar"]), new["h_regular"][mine]["verdict"]["verdict"]])
        out[f"h_regular_{mine}"] = {"pilot_table": pv["table"], "here_table": st["table"],
                                    "pilot_balanced_accuracy": pv["balanced_accuracy"],
                                    "here_balanced_accuracy_equal_strata": st["balanced_accuracy_equal_strata"],
                                    "pilot_weighted": pv.get("balanced_accuracy_population_weighted"),
                                    "here_weighted": st["balanced_accuracy_weighted"],
                                    "here_weighted_ci": st["balanced_accuracy_weighted_ci"],
                                    "here_exact_upper_bound": st["unstable_with_Y1"]["exact_upper_bound"]}
    for mine, text, target in (("with_drift", "with the drift test (the pilot's primary)", "rho50_primary"),
                               ("primary", "without the drift test (PROTOCOL primary)", "rho50_drift_off")):
        g, p = new["h_graded"][mine], pg[target]
        for s in ("S0", "S1", "S2", "S3", "S4", "S5"):
            rows_g.append([text, s, f(p["spearman"][s]["rho"]), f(g["spearman"][s]["rho"]), ci(p["spearman"][s]["ci"][:2]),
                           ci(g["spearman"][s]["ci"])])
        for d in ("S4-S0", "S2-S0", "S3-S0"):
            if d in p["difference"] and d in g["difference"]:
                rows_g.append([text, d, f(p["difference"][d]["value"]), f(g["difference"][d]["value"]),
                               ci(p["difference"][d]["ci"][:2]), ci(g["difference"][d]["ci"])])
        rows_g.append([text, "n; rho_50 inside / below / above the ladder", str(p["n"]),
                       f"{g['n']}; {g['rho50_inside_ladder']} / {g['rho50_below_ladder']} / {g['rho50_above_ladder']}", "-", "-"])
        rows_g.append([text, "verdict by the bar of PROTOCOL section 7", "-", g["verdict"]["verdict"], "-", "-"])
        out[f"h_graded_{mine}"] = {"pilot": {k: v["rho"] for k, v in p["spearman"].items()},
                                   "here": {k: v["rho"] for k, v in g["spearman"].items()},
                                   "pilot_S4_minus_S0": p["difference"]["S4-S0"], "here_S4_minus_S0": g["difference"]["S4-S0"],
                                   "here_verdict": g["verdict"]}
    L = ["# The pilot's stored outputs (roadmap_case2, 72 orbits) re-analysed with analyse_lockbox.py\n",
         "Development data: these numbers carry no weight. Table cells: S=1,Y=1 / S=1,Y=0 / S=0,Y=1 / S=0,Y=0.\n",
         "\n## H-regular\n",
         "| label | table, pilot | table, here | balanced accuracy, pilot | equal-strata, here | weighted to the family, pilot | "
         "weighted, here | exact upper bound of bar (ii), here | lower bound of bar (i), here | verdict by the bar, here |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    L += ["| " + " | ".join(r) + " |" for r in rows_r]
    L += ["\nThe pilot's analysis gives no family-weighted value for the label without the drift test.\n",
          "\n## H-graded (Spearman rank correlation with rho_50)\n",
          "| label | quantity | pilot | here | interval, pilot | interval, here |", "|---|---|---|---|---|---|"]
    L += ["| " + " | ".join(r) + " |" for r in rows_g]
    d = ROOT / "results" / "080_lockbox_smoke" / "pilot_reanalysis"
    (d / "pilot_comparison.md").write_text("\n".join(L) + "\n")
    pl.write_json(d / "pilot_comparison.json", out)
    print("\n".join(L))


if __name__ == "__main__":
    main()
