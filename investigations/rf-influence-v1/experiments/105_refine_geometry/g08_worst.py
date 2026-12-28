"""DEVELOPMENT, exploratory. Step 8: where the recommended candidate (`frac_prim`) is worst.

Reads log_ratios.csv, candidates.parquet and the master orbit table. lr = log10(measured rho_50 /
predicted); lr > 0: the candidate is too strict, lr < 0: too generous. Writes worst.md, worst.json
and worst_orbits.csv:
  W1  orbits off by more than a factor 3 (|lr| > log10 3) and by more than a factor 2, per set,
      for frac_prim, first_prim_cal, second_prim_cal and ref_S2
  W2  the eight worst orbits of each set with what gives the prediction
  W3  median lr by the class of the line that limits most rays, by the distance of a stability
      angle from 0 or 1/2 ("edge distance"), by turns of the slower angle within the horizon,
      by margin band, by the eigenvalue ratio of the twist matrix and by the condition number
Run: .env/bin/python experiments/105_refine_geometry/g08_worst.py
"""
import math

import numpy as np
import pandas as pd

import g_lib as GL
import g_score as GS
from g_lib import M

CANDS = ("frac_prim", "first_prim_cal", "second_prim_cal", "ref_S2")
SETS = ("opened", "R4", "pilot2", "R3", "R2b_long", "R2b")


def main():
    L = pd.read_csv(GL.OUT / "log_ratios.csv")
    C = pd.read_parquet(GL.OUT / "candidates.parquet")
    D = pd.read_parquet(GL.MASTER / "dev_orbits.parquet")
    X = L.merge(C[["set", "orbit_id", "frac_prim", "ref_S2", "edge_distance", "frac_line_k1", "frac_line_k2", "frac_line_n",
                   "frac_line_order", "frac_line_type", "frac_line_share", "prim_mult", "n_final"]], on=["set", "orbit_id"])
    X = X.merge(D[["set", "orbit_id", "stratum", "margin", "sigma_1", "sigma_2", "omega_1", "omega_2", "tau_eig_ratio_S5", "cond_V",
                   "L", "kappa_exact", "tau_err_rel"]], on=["set", "orbit_id"])
    X["limiting_line"] = ["(%d,%d)=%d %s%d" % (a, b, n, t, o) for a, b, n, t, o in
                          zip(X.frac_line_k1, X.frac_line_k2, X.frac_line_n, X.frac_line_type, X.frac_line_order)]
    md = ["# Experiment 105: where the recommended candidate is worst (DEVELOPMENT phase, exploratory)", "",
          "Written by `experiments/105_refine_geometry/g08_worst.py`. lr = log10(measured rho_50 / predicted), label v2, orbits with the "
          "measured radius inside the ladder. lr > 0: too strict; lr < 0: too generous.", ""]
    out = {"W1": {}, "W3": {}}
    md += ["## W1. Orbits off by more than a factor 3 and 2", "",
           "| set | scored | " + " | ".join(f"`{c}`: >3 (strict / generous), >2" for c in CANDS) + " |", "|---|---|" + "---|" * len(CANDS)]
    for s in SETS:
        b = X[GS.set_mask(X, s)]
        row = [s, str(int(b["lr_frac_prim"].notna().sum()))]
        out["W1"][s] = {}
        for c in CANDS:
            v = b["lr_" + c].dropna()
            t3, t2 = math.log10(3), math.log10(2)
            out["W1"][s][c] = {"n": int(len(v)), "off3": int((v.abs() > t3).sum()), "strict3": int((v > t3).sum()),
                               "generous3": int((v < -t3).sum()), "off2": int((v.abs() > t2).sum())}
            row.append(f"{(v.abs() > t3).sum()} ({(v > t3).sum()} / {(v < -t3).sum()}), {(v.abs() > t2).sum()}")
        md.append("| " + " | ".join(row) + " |")
    md += ["", "## W2. The eight worst orbits of each set (`frac_prim`)", ""]
    worst = []
    cols = ["orbit_id", "rho50_v2_final", "frac_prim", "lr_frac_prim", "lr_ref_S2", "limiting_line", "frac_line_share", "edge_distance",
            "turns_slow_angle", "stratum", "sigma_1", "sigma_2", "omega_1", "omega_2", "tau_eig_ratio_S5", "cond_V", "L"]
    for s in ("opened", "R4", "pilot2", "R3", "R2b_long"):
        b = X[GS.set_mask(X, s) & X["lr_frac_prim"].notna()].copy()
        b["abs"] = b["lr_frac_prim"].abs()
        b = b.sort_values("abs", ascending=False).head(8)
        worst.append(b.assign(scoring_set=s))
        md += [f"**{s}**", "", "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
        for _, r in b.iterrows():
            md.append("| " + " | ".join((f"{r[c]:.3g}" if isinstance(r[c], (float, np.floating)) else str(r[c])) for c in cols) + " |")
        md.append("")
    pd.concat(worst).drop(columns=["abs"]).to_csv(GL.OUT / "worst_orbits.csv", index=False)
    md += ["## W3. Median lr of `frac_prim` (and of `ref_S2`) by group: median / orbits", ""]
    groups = {
        "class of the limiting line": lambda b: b["frac_line_type"] + b["frac_line_order"].astype(str),
        "edge distance": lambda b: pd.cut(b["edge_distance"], [0, 0.001, 0.003, 0.01, 0.03, 0.25]).astype(str),
        "turns of the slower angle": lambda b: pd.cut(b["turns_slow_angle"], [0, 4, 20, 100, 1e9]).astype(str),
        "margin band": lambda b: b["stratum"].astype(str),
        "eigenvalue ratio of tau": lambda b: pd.cut(b["tau_eig_ratio_S5"], [0, 0.01, 0.1, 1.0]).astype(str),
        "condition number": lambda b: pd.cut(b["cond_V"], [0, 30, 100, 1e9]).astype(str),
        "Krein signs": lambda b: b["sigma_1"].astype(int).astype(str) + "," + b["sigma_2"].astype(int).astype(str),
    }
    for gname, fn in groups.items():
        md += [f"**By {gname}**", "", "| set | group: frac_prim median (ref_S2 median) / orbits |", "|---|---|"]
        out["W3"][gname] = {}
        for s in ("opened", "R4", "pilot2", "R3", "R2b_long", "R2b"):
            b = X[GS.set_mask(X, s) & X["lr_frac_prim"].notna()]
            t = b.groupby(fn(b)).agg(med=("lr_frac_prim", "median"), ref=("lr_ref_S2", "median"), n=("lr_frac_prim", "size"))
            out["W3"][gname][s] = {str(k): [float(v.med), float(v.ref), int(v.n)] for k, v in t.iterrows()}
            md.append(f"| {s} | " + "; ".join(f"{k}: {v.med:+.2f} ({v.ref:+.2f}) / {int(v.n)}" for k, v in t.iterrows()) + " |")
        md.append("")
    M.write_json(GL.OUT / "worst.json", out)
    (GL.OUT / "worst.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
