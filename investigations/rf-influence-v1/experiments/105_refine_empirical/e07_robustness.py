"""Experiment 105, step 7: does the comparison of rho_self with rho_S2 depend on the outcome
label or on the horizon?  DEVELOPMENT PHASE, EXPLORATORY.

    nice -n 5 .env/bin/python experiments/105_refine_empirical/e07_robustness.py

Same scoring function, with the measured radius and the per-rung outcome taken under: label v2
at the final horizon (the main analysis), label v2 at the half horizon, the label with the
departure bound off, and the frozen primary label (both at the final horizon).
Writes results/105_refine_empirical/robustness.md, robustness.json.
"""
import numpy as np
import pandas as pd

import lib105 as L
import forms105 as F
import candidate as C


def main():
    d = L.load_orbits()
    P = F.Pairs(d, 6)
    X, _ = F.features(d)
    rself = P.radius(mask=P.t.self)
    cands = {"REF1 rho_S2": d.rho_S2.to_numpy(), "E1 rho_self": rself,
             "E2 min(rho_self, 0.257 rho_tw)": np.fmin(rself, C.C_TW_DEVELOPMENT * X.rtw.to_numpy())}
    variants = [("label v2, final horizon (main)", "rho50_v2_final", "rho50_code_v2_final", "v2", "final"),
                ("label v2, half horizon", "rho50_v2_half", "rho50_code_v2_half", "v2", "half"),
                ("departure bound off, final horizon", "rho50_off_final", "rho50_code_off_final", "off", "final"),
                ("frozen primary label, final horizon", "rho50_primary_final", "rho50_code_primary_final", "primary", "final")]
    rows = []
    for vname, rc, cc, lab, hor in variants:
        for cname, pred in cands.items():
            sc = L.score(d, pred, n_boot=0, rho_col=rc, code_col=cc, label=lab, horizon=hor)
            r = {"outcome": vname, "candidate": cname}
            for s in L.SCORE_SETS:
                r[f"{s}: inside / median x / Spearman / near"] = (f"{sc[s]['n_inside']} / {sc[s]['med']:+.2f} / "
                                                                  f"{sc[s]['spearman']:.2f} / {sc[s]['near_acc']:.3f}")
            r["sd of medians"] = round(sc["transfer"]["sd_med"], 3)
            r["pooled 68 % of abs(x)"] = round(sc["transfer"]["pooled_abs_p68"], 3)
            rows.append(r)
    T = pd.DataFrame(rows)
    md = ["# Experiment 105, step 7: other labels and the half horizon (DEVELOPMENT, exploratory)", "",
          "Under the frozen primary label many orbits of the opened family have a radius below the ladder for a reason "
          "the size estimate does not describe (REPORT.md section 5); the row is given for completeness.", "",
          L.to_md(T, index=False), ""]
    (L.OUT / "robustness.md").write_text("\n".join(md) + "\n")
    L.write_json(L.OUT / "robustness.json", rows)
    print("\n".join(md))


if __name__ == "__main__":
    main()
