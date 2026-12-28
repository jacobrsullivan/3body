"""Campaign 2, phase 0, experiment 004: the tables of the report, formed from the result files.

DEVELOPMENT work; nothing here is a test result. Writes results/004_symbolic_search/tables.md and
tables_n2_n3.csv. Every table names the file and the columns it is formed from.

  env -u RFI_UNSEAL_LOCKBOX PYTHONDONTWRITEBYTECODE=1 <V1>/.env/bin/python -B report_tables.py
"""
import json
import os

import numpy as np
import pandas as pd

import sslib as S

R = S.OUT
TAGS = ["family_group", "family_group_orbit_inputs", "family_supergroup", "family_supergroup_orbit_inputs",
        "family_group_orbit_weights"]


def md(df, nd=3):
    df = df.copy()
    for c in df.columns:
        if df[c].dtype.kind == "f":
            df[c] = df[c].map(lambda v: "" if pd.isna(v) else ("%+.*f" % (nd, v) if c.startswith(("median", "par_", "N2 med", "N3 med")) else "%.*f" % (nd, v)))
    out = ["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)]
    for _, r in df.iterrows():
        out.append("| " + " | ".join(str(v) for v in r.values) + " |")
    return "\n".join(out)


def have(name):
    return os.path.exists(os.path.join(R, name))


def main():
    L = ["# Tables of experiment 004 (symbolic search)", "",
         "*Written by `experiments/004_symbolic_search/report_tables.py`. DEVELOPMENT data: every orbit was measured in campaign 1; nothing here is a test result. Loss = mean over the left-out groups of the mean square of x = log10(rho_50 / P) on the left-out group, in dex squared; its root is given as RMS.*", ""]
    # ---- T1
    rows = []
    for tag in TAGS:
        if not have("summary_%s.json" % tag):
            continue
        s = json.load(open(os.path.join(R, "summary_%s.json" % tag)))
        r = {"run (tag)": tag, "units left out in turn": len(s["units"]), "inputs": s["inputs"], "formulas scored": s["formulas_scored"],
             "best formula by the leave-out loss": "`%s`" % s["best_formula_lgo"],
             "its leave-out loss": s["best_loss_lgo"], "RMS (dex)": np.sqrt(s["best_loss_lgo"]),
             "best in-sample loss of any formula": s["best_loss_in_sample"],
             "nested leave-out loss": s["nested_loss"],
             "one radius per fold": s["loss_lgo_one_radius"], "form R, no refit": s["loss_form_R_no_refit"],
             "form V, no refit": s["loss_form_V_no_refit"],
             "form V, prefactors refitted per fold": list(s["loss_lgo_refitted_rule"].values())[1]}
        for how in ("within", "global"):
            f = "null_%s_%s.csv" % (tag, how)
            if have(f):
                n = pd.read_csv(os.path.join(R, f))
                n = n[n.run != "actual"]
                r["shuffled %s (%d runs): best leave-out loss, min / median" % (how, len(n))] = "%.3f / %.3f" % (n.best_loss_lgo.min(), n.best_loss_lgo.median())
                r["shuffled %s: nested loss, min / median" % how] = "%.3f / %.3f" % (n.nested_loss.min(), n.nested_loss.median())
        rows.append(r)
    T1 = pd.DataFrame(rows).fillna("not run")
    L += ["## T1. The searches and their references", "",
          "Source: `summary_<tag>.json` (keys `best_loss_lgo`, `best_formula_lgo`, `best_loss_in_sample`, `nested_loss`, `loss_lgo_one_radius`, `loss_form_R_no_refit`, `loss_form_V_no_refit`, `loss_lgo_refitted_rule`) and `null_<tag>_<how>.csv` (columns `best_loss_lgo`, `nested_loss`, rows other than `actual`).", "",
          md(T1.set_index("run (tag)").T.reset_index().rename(columns={"index": "quantity"}), 4), ""]
    # ---- T2 / T3 / T4 for the two main runs
    n2n3 = []
    for tag in TAGS[:4]:
        if not have("top_%s.csv" % tag):
            continue
        s = json.load(open(os.path.join(R, "summary_%s.json" % tag)))
        T = pd.read_csv(os.path.join(R, "top_%s.csv" % tag))
        F = pd.read_csv(os.path.join(R, "scores_%s.csv.gz" % tag)).set_index("text")
        par = [c for c in T.columns if c.startswith("par_") and c != "par_share_first_term"]
        rows = []
        for name, g in T.groupby("formula", sort=False):
            ins = g[g.fold_left_out == "none (in sample)"].iloc[0]
            folds = g[(g.fold_left_out != "none (in sample)") & (g.read_on == g.fold_left_out)]
            r = {"formula": "`%s`" % name, "rank": int(F.rank_lgo[name]), "free numbers": int(F.n_free[name]),
                 "leave-out loss": F.loss_lgo[name], "in-sample loss": F.loss_in_sample[name]}
            for c in par:
                if folds[c].notna().any():
                    r[c[4:] + ": all orbits"] = "%+.3f" % ins[c]
                    r[c[4:] + ": range over the folds"] = "%+.3f to %+.3f" % (folds[c].min(), folds[c].max())
            r["median x over the folds, min to max"] = "%+.3f to %+.3f" % (folds.median_x.min(), folds.median_x.max())
            r["mean width 16-84 % of x"] = folds.width_16_84.mean()
            r["mean rank correlation inside the left-out unit"] = folds.spearman.mean()
            rows.append(r)
        L += ["## T2 (%s). The best five formulas by the leave-out loss, and the best with one and with two free numbers" % tag, "",
              "Source: `top_%s.csv` (columns `par_*` per fold, `median_x`, `width_16_84`, `spearman`; rows with `read_on` equal to `fold_left_out`) and `scores_%s.csv.gz` (columns `rank_lgo`, `loss_lgo`, `loss_in_sample`). log10_A is the base-10 logarithm of the prefactor A." % (tag, tag), "",
              md(pd.DataFrame(rows).fillna("")), ""]
        # per left-out unit, best formula
        best = T[(T.formula == T.formula.iloc[0]) & (T.fold_left_out != "none (in sample)")]
        L += ["## T4 (%s). The best formula `%s` read on every left-out unit" % (tag, T.formula.iloc[0]), "",
              "Source: `top_%s.csv`, the rows of that formula." % tag, "",
              md(best[["fold_left_out", "read_on", "n", "median_x", "width_16_84", "rms_x", "spearman"] + [c for c in par if best[c].notna().any()]]), ""]
        # N2 / N3
        B = pd.read_csv(os.path.join(R, "baselines_%s.csv" % tag))
        N = pd.read_csv(os.path.join(R, "nested_%s.csv" % tag))
        N = N.rename(columns={"outer_unit_left_out": "fold_left_out"})
        N["formula"] = "nested pick: `" + N.formula_picked_without_it + "`"
        allr = pd.concat([B, T.assign(formula="`" + T.formula + "`"), N], ignore_index=True)
        rows = []
        for name, g in allr.groupby("formula", sort=False):
            r = {"search": tag, "radius": name}
            for s_ in ("N2", "N3"):
                q = g[g.read_on == s_ + "_deciding"]
                if len(q) == 0:
                    continue
                q = q.iloc[0]
                r.update({"%s median x" % s_: q.median_x, "%s width 16-84 %%" % s_: q.width_16_84,
                          "%s RMS x" % s_: q.rms_x, "%s rank correlation" % s_: q.spearman})
            if len(r) > 2:
                rows.append(r)
        n2n3 += rows
        L += ["## T3 (%s). The 64 deciding orbits of N2 and of N3, each read with its unit left out of the fit" % tag, "",
              "Source: `baselines_%s.csv`, `top_%s.csv`, `nested_%s.csv`; rows with `read_on` = `N2_deciding` or `N3_deciding`; columns `median_x`, `width_16_84`, `rms_x`, `spearman`. x = log10(rho_50 / P); positive: the predicted radius is too small. A nested pick is the formula chosen without the unit of the row; it may differ between N2 and N3." % (tag, tag, tag), "",
              md(pd.DataFrame(rows).drop(columns=["search"]).fillna("")), ""]
        rb = s["best_by_inputs_allowed"]
        L += ["## T5 (%s). The best formula when inputs are taken away" % tag, "",
              "Source: `summary_%s.json`, key `best_by_inputs_allowed`." % tag, "",
              md(pd.DataFrame([{"inputs allowed": k, "formulas": v["formulas"], "best formula by the leave-out loss": "`%s`" % v["best_formula_lgo"],
                                "leave-out loss": v["loss_lgo"], "in-sample loss": v["loss_in_sample"]} for k, v in rb.items()]), 4), "",
              md(pd.DataFrame([{"family of formulas": k, "formulas": v["n"], "best by the leave-out loss": "`%s`" % v["formula"],
                                "leave-out loss": v["loss_lgo"]} for k, v in s["best_per_family"].items()]), 4), ""]
    pd.DataFrame(n2n3).to_csv(os.path.join(R, "tables_n2_n3.csv"), index=False, float_format="%.4g")
    # ---- nulls in detail
    rows = []
    for tag in TAGS:
        for how in ("within", "global"):
            f = "null_%s_%s.csv" % (tag, how)
            if not have(f):
                continue
            n = pd.read_csv(os.path.join(R, f))
            a, n = n[n.run == "actual"].iloc[0], n[n.run != "actual"]
            for c, lab in (("best_loss_lgo", "best leave-out loss"), ("nested_loss", "nested leave-out loss"),
                           ("best_loss_in_sample", "best in-sample loss"),
                           ("mean_spearman_inside_left_out_units", "mean rank correlation inside the left-out units, best formula"),
                           ("N2_median_x", "N2 deciding: median x of the best formula"), ("N2_spearman", "N2 deciding: rank correlation"),
                           ("N3_median_x", "N3 deciding: median x of the best formula"), ("N3_spearman", "N3 deciding: rank correlation"),
                           ("N2_rms_x", "N2 deciding: RMS x"), ("N3_rms_x", "N3 deciding: RMS x")):
                rows.append({"run (tag)": tag, "shuffle": how, "runs": len(n), "quantity": lab, "actual": a[c],
                             "shuffled: min": n[c].min(), "median": n[c].median(), "max": n[c].max(),
                             "shuffles at least as good as actual": int((n[c] <= a[c]).sum()) if "loss" in c or "RMS" in lab else ""})
    if rows:
        L += ["## T6. What the same search finds when rho_50 is shuffled", "",
              "Source: `null_<tag>_<how>.csv`; row `actual` against the other rows. within: rho_50 shuffled among the orbits of each family group; global: among all orbits.", "",
              md(pd.DataFrame(rows), 4), ""]
    # ---- record check
    if have("phase_check_spread.csv"):
        sp = pd.read_csv(os.path.join(R, "phase_check_spread.csv"))
        sc = pd.read_csv(os.path.join(R, "phase_check_scores.csv"))
        L += ["## T7. N3c is a quantity of the record: factor between the largest and the smallest N3c of one orbit", "",
              "Source: `phase_check_spread.csv` (from `phase_check_h3.csv`). Four starting phases (stored, +0.25, +0.5, +0.75 of the period); three numberings of the bodies at the stored phase.", "",
              md(sp, 2), "",
              "## T8. The left-out unit read with another record of the same orbits (free numbers from the other units, stored records)", "",
              "Source: `phase_check_scores.csv`; columns `median_x`, `width_16_84`, `rms_x`, `spearman`.", ""]
        for f in sc.formula.unique()[[0, -2]] if sc.formula.nunique() > 1 else sc.formula.unique():
            q = sc[(sc.formula == f) & sc.read_on.isin(["N2_deciding", "N3_deciding", "G05_lagrange"])]
            L += ["Formula `%s`:" % f, "", md(q[["read_on", "record_of_the_left_out_orbits", "n", "median_x", "width_16_84", "rms_x", "spearman"]]), ""]
    open(os.path.join(R, "tables.md"), "w").write("\n".join(L) + "\n")
    print("tables.md written,", len(L), "lines")


if __name__ == "__main__":
    main()
