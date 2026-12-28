"""DEVELOPMENT, exploratory. Step 9: the condensed tables of the README, from scores.json.
Writes results/105_refine_geometry/summary.md. Run: .env/bin/python experiments/105_refine_geometry/g09_summary.py"""
import json

import g_lib as GL
import g_score as GS

MAIN = ["ref_S2", "ref_L", "ref_const", "ray_mean", "first_near", "first", "first_cal", "first_o3_cal", "first_o2_cal", "second", "second_cal",
        "o2_or_second_cal", "open_cal", "first_beat_cal", "frac", "frac_open", "S2_prim", "first_prim_cal", "second_prim_cal", "frac_prim"]


def main():
    S = json.loads((GL.OUT / "scores.json").read_text())["candidates"]
    md = ["# Experiment 105: condensed tables (DEVELOPMENT phase, exploratory)", "",
          "From `results/105_refine_geometry/scores.json` (all candidates: `scores.md`).", "",
          "## T1. Per set: median of log10(measured / predicted) (half of the 16 % to 84 % range) / Spearman / share of near pairs right", "",
          "| candidate | tuned numbers | " + " | ".join(GS.SCORE_SETS) + " |", "|---|---|" + "---|" * len(GS.SCORE_SETS)]
    for n in MAIN:
        s = S[n]
        tn = ", ".join(f"{k} = {v:.3g}" for k, v in s["tuned_numbers"].items()) or "none"
        cells = []
        for name in GS.SCORE_SETS:
            x = s["sets"][name]
            cells.append(f"{x['med']:+.2f} ({x['half_width']:.2f}) / {x['spearman']:.2f} / {x['near_acc']:.2f}")
        md.append(f"| `{n}` | {tn} | " + " | ".join(cells) + " |")
    md += ["", "## T2. Transfer over " + ", ".join(GS.TRANSFER_SETS), "",
           "| candidate | sd of the five set medians [95 %] | largest minus smallest set median | pooled half width [95 %] | pooled rms | "
           "set-balanced half width | replicates with sd below ref_S2 | sd, R2b all in place of R2b_long | pooled half width, same |",
           "|---|---|---|---|---|---|---|---|---|"]
    for n in MAIN:
        s, t, b, t2 = S[n], S[n]["transfer"], S[n]["transfer_boot"], S[n]["transfer_R2ball"]
        md.append(f"| `{n}` | {t['set_median_sd']:.3f} [{b['set_median_sd_ci'][0]:.3f}, {b['set_median_sd_ci'][1]:.3f}] | {t['set_median_range']:.3f} | "
                  f"{t['pooled_half_width']:.3f} [{b['pooled_half_width_ci'][0]:.3f}, {b['pooled_half_width_ci'][1]:.3f}] | {t['pooled_rms']:.3f} | "
                  f"{t['balanced_half_width']:.3f} | {b['share_sd_below_ref_S2']:.2f} | {t2['set_median_sd']:.3f} | {t2['pooled_half_width']:.3f} |")
    md += ["", "## T3. Spearman rank correlation with its 95 % bootstrap interval", "",
           "| candidate | " + " | ".join(GS.SCORE_SETS) + " |", "|---|" + "---|" * len(GS.SCORE_SETS)]
    for n in ("ref_S2", "ref_L", "first", "second", "frac", "S2_prim", "first_prim", "second_prim", "frac_prim"):
        md.append(f"| `{n}` | " + " | ".join(f"{S[n]['sets'][k]['spearman']:.2f} [{S[n]['sets'][k]['spearman_ci'][0]:.2f}, {S[n]['sets'][k]['spearman_ci'][1]:.2f}]"
                                             for k in GS.SCORE_SETS) + " |")
    md += ["", "## T5. Share of near pairs right, minus that of ref_S2, with a paired 95 % bootstrap interval (orbits resampled inside the set)", "",
           "| candidate | " + " | ".join(GS.SCORE_SETS) + " |", "|---|" + "---|" * len(GS.SCORE_SETS)]
    for n in ("ref_S2_cal", "first_cal", "second_cal", "frac", "first_prim_cal", "second_prim_cal", "frac_prim"):
        md.append(f"| `{n}` | " + " | ".join(f"{S[n]['sets'][k]['near_acc_minus_ref_S2']:+.3f} [{S[n]['sets'][k]['near_acc_minus_ref_S2_ci'][0]:+.3f}, "
                                             f"{S[n]['sets'][k]['near_acc_minus_ref_S2_ci'][1]:+.3f}]" for k in GS.SCORE_SETS) + " |")
    md += ["", "## T4. Orbits scored and near pairs per set", "", "| | " + " | ".join(GS.SCORE_SETS) + " |", "|---|" + "---|" * len(GS.SCORE_SETS),
           "| orbits | " + " | ".join(str(S["ref_S2"]["sets"][k]["n"]) for k in GS.SCORE_SETS) + " |",
           "| measured radius inside the ladder | " + " | ".join(str(S["ref_S2"]["sets"][k]["n_inside"]) for k in GS.SCORE_SETS) + " |",
           "| near pairs | " + " | ".join(str(S["ref_S2"]["sets"][k]["near_pairs"]) for k in GS.SCORE_SETS) + " |", ""]
    (GL.OUT / "summary.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
