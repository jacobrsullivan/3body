"""Round 4 design, scout "rule": the condensed tables of REPORT.md, printed from the summary files.

Reads forms_summary.json (r4_forms.py). Prints markdown; writes report_tables.md beside the summaries.
Nothing is computed beyond rounding.
"""
import json

import r4_data as D

ORDER = list(D.R3_SETS + D.DEV_SETS)
FAMILIES = ["opened", "case1", "case2", "equal_mass", "lagrange", "hier_retro", "hier_pro"]
ROWS = [("PU", "PU (recommended primary)"), ("P4", "P3* (round-3 form, basis-free cloud)"), ("reg_P", "registered P of round 3"), ("PK", "PK (P3* without sign-definite lines)"),
        ("PU_all", "PU with all lines"), ("PU_nocap", "PU without the cap"), ("rho_geo4", "rho_geo of P3*, no cap"),
        ("rho_S2", "rho_S2"), ("rho_self", "rho_self"), ("cov", "rho_cov x 0.637, no cap"), ("cov_cap", "min(rho_cov x 0.637, 1.41 / E_perp)"),
        ("closed", "closed form: mean ray, 1.41 / E_rms")]


def f(v, sign=False, nd=3):
    return "-" if v is None else (f"{v:+.{nd}f}" if sign else f"{v:.{nd}f}")


def main():
    J = json.loads((D.OUT / "forms_summary.json").read_text())
    fx, ft = J["fixed"], J["fitted"]
    md = []
    for key, title, sign in (("median_x", "Median x", True), ("half_width", "Half width of x", False), ("share", "Share of near pairs right", False)):
        md.append(f"**{title}**\n")
        md.append("| Candidate | " + " | ".join(ORDER) + " |\n|---|" + "---|" * len(ORDER))
        for k, lab in ROWS:
            md.append(f"| {lab} | " + " | ".join(f(fx[k]["sets"][s][key], sign) for s in ORDER) + " |")
        if key == "share":
            md.append("| one radius per set, refitted on the outcomes (not a prediction) | " + " | ".join(f(J["C0"][s]["share"]) for s in ORDER) + " |")
        md.append("")
    md.append("**Per family, and over the seven families**\n")
    md.append("| Candidate | share of near pairs right: " + " | ".join(FAMILIES) + " | mean of the seven | all orbits pooled | abs(median x): mean of the seven | largest | half width: mean of the seven |\n|---|" + "---|" * (len(FAMILIES) + 5))
    for k, lab in ROWS + [("P4_C1", "P3* with the cap 1 / E_perp"), ("PU_C1", "PU with the cap 1 / E_perp"), ("PK_C0.71", "PK with the cap 0.71 / E_perp"),
                          ("P4_f0.25_0.25_1", "P3* with fractions 0.25, 0.25, 1"), ("P4_f1_1_1", "P3* with every fraction 1")]:
        r = fx[k]
        md.append(f"| {lab} | " + " | ".join(f(r["families"][g]["share"]) for g in FAMILIES) + f" | {f(r['mean_family_share'])} | {f(r['pooled']['share'])} | {f(r['mean_family_abs_median'])} | {f(r['max_family_abs_median'])} | {f(r['mean_family_half_width'])} |")
    md.append("")
    md.append("| Candidate | median x: " + " | ".join(FAMILIES) + " | orbits within a factor 2, of " + str(fx["PU"]["pooled"]["with_x"]) + " with a radius inside the ladder |\n|---|" + "---|" * (len(FAMILIES) + 1))
    for k, lab in ROWS:
        r = fx[k]
        md.append(f"| {lab} | " + " | ".join(f(r["families"][g]["median_x"], True) for g in FAMILIES) + f" | {r['pooled']['within_factor_2']} |")
    md.append("")
    md.append("**Forms with one fitted number, one family left out** (mean over the seven left-out families)\n")
    md.append("| Form | value fitted on all seven | values fitted with one family left out | spread of the values that suit each family alone, decades | share of near pairs right | abs(median x) | largest | half width |\n|---|---|---|---|---|---|---|---|")
    for k in ("firstK_fit", "first_fit", "PU_Cfit", "P4_Cfit", "PK_Cfit", "geo_fit", "cov_cap_fit", "cov_fit", "S2_fit", "self_fit", "closed_fit", "cap_fit", "one_radius"):
        r = ft[k]
        lo = sorted(r["left_out"][g]["value"] for g in FAMILIES)
        md.append(f"| {r['label']} | {r['fitted_on_all']:.3g} | {lo[0]:.3g} to {lo[-1]:.3g} | {r['own_spread_decades']:.2f} | {f(r['lofo_mean_share'])} | {f(r['lofo_mean_abs_median'])} | {f(r['lofo_max_abs_median'])} | {f(r['lofo_mean_half_width'])} |")
    md.append("")
    for k in ("firstK_fit", "PU_Cfit"):
        r = ft[k]
        md.append(f"*{r['label']}*, family by family:\n")
        md.append("| | " + " | ".join(FAMILIES) + " |\n|---|" + "---|" * len(FAMILIES))
        md.append("| value that suits the family alone | " + " | ".join(f"{r['own'][g]['value']:.3g}" for g in FAMILIES) + " |")
        md.append("| value fitted on the six others | " + " | ".join(f"{r['left_out'][g]['value']:.3g}" for g in FAMILIES) + " |")
        md.append("| left out: median x | " + " | ".join(f(r["left_out"][g]["median_x"], True) for g in FAMILIES) + " |")
        md.append("| left out: half width of x | " + " | ".join(f(r["left_out"][g]["half_width"]) for g in FAMILIES) + " |")
        md.append("| left out: share of near pairs right | " + " | ".join(f(r["left_out"][g]["share"]) for g in FAMILIES) + " |")
        md.append("")
    md.append("**Paired differences in the share of near pairs right, candidate minus P3*** (95 % intervals, orbits of the family resampled 2,000 times)\n")
    md.append("| Candidate | " + " | ".join(FAMILIES) + " |\n|---|" + "---|" * len(FAMILIES))
    for k, lab in (("PU", "PU"), ("PK", "PK"), ("PU_all", "PU with all lines"), ("rho_S2", "rho_S2"), ("cov_cap", "min(rho_cov x 0.637, 1.41 / E_perp)")):
        r = J["paired_vs_P4"][k]
        md.append(f"| {lab} | " + " | ".join(f"{r[g]['difference']:+.3f} [{r[g]['lo']:+.3f}, {r[g]['hi']:+.3f}]" for g in FAMILIES) + " |")
    md.append("")
    for fam, lab in (("hier_pro", "prograde (set U)"), ("hier_retro", "retrograde (sets H and devH)")):
        md.append(f"**Along the period ratio X, {lab}: median x per band**\n")
        md.append("| Band of X | orbits | median rho_50 | orbits whose rho_geo level is carried by a sign-definite line | P3* | PU | PU with all lines | PK | 1.41 / E_perp alone | rho_S2 | median rho_50 x E_perp |\n|---|---|---|---|---|---|---|---|---|---|---|")
        for r in J["along_X"][fam]:
            md.append(f"| {r['band']} | {r['orbits']} | {r['median_rho50']:.3g} | {r['definite_main']} | {f(r['P3*'], True)} | {f(r['PU'], True)} | {f(r['PU, all lines'], True)} | {f(r['PK'], True)} | "
                      f"{f(r['1.41 / E_perp'], True)} | {f(r['rho_S2'], True)} | {10 ** r['log10_rho50_E']:.2f} |")
        md.append("")
    md.append("**The largest order of a line that is counted** (PU with another order limit; mean over the seven families)\n")
    md.append("| Lines | order limit | share of near pairs right | abs(median x) | largest | half width | median x: " + " | ".join(FAMILIES) + " |\n|---|---|---|---|---|---|" + "---|" * len(FAMILIES))
    for name, lab in (("K", "without sign-definite lines"), ("all", "all lines")):
        for cap in (2, 3, 4, 5, 6):
            r = J["orders"][f"{name}_o{cap}"]
            md.append(f"| {lab} | {cap} | {f(r['mean_share'])} | {f(r['mean_abs_median'])} | {f(r['max_abs_median'])} | {f(r['mean_half_width'])} | " + " | ".join(f(r["families"][g]["median_x"], True) for g in FAMILIES) + " |")
    md.append("")
    (D.OUT / "report_tables.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
