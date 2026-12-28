"""Round 3, first look by the coordinator (25 December 2026). DEVELOPMENT, EXPLORATORY, in-sample.

Question: would a yes/no rule "regular at distance rho when rho <= c * rho_S2" agree with the
measured radius on the 141 sampled linearly stable orbits of the opened family?
rho_S2 is S2 converted to a distance by experiment 084. The measured radius is rho50 under the
frozen label and with the departure bound off. Orbits whose radius lies below the ladder are
given 1e-6, above it 1.0. Nine rungs from 1e-5 to 1e-1.

Run from the campaign folder:  .env/bin/python experiments/103_round3_first_look/first_look.py
Reads results/084_opening1_diagnosis/q1_linearly_stable_orbits.csv
Writes results/103_round3_first_look/first_look.txt
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
q = pd.read_csv(ROOT / "results/084_opening1_diagnosis/q1_linearly_stable_orbits.csv")
out = [f"orbits {len(q)}"]
ladder = 10.0 ** np.arange(-5, -0.99, 0.5)
for lab in ["rho50_primary", "rho50_departure_off"]:
    code = q[lab.replace("rho50", "rho50_code")]
    r = np.where(code == -1, 1e-6, np.where(code == 1, 1.0, q[lab]))
    for c in [0.5, 1.0, 1.26, 2.0]:
        tp = fp = tn = fn = 0
        for rho in ladder:
            pred = c * q.rho_S2 >= rho
            meas = r >= rho
            tp += int((pred & meas).sum()); fp += int((pred & ~meas).sum())
            tn += int((~pred & ~meas).sum()); fn += int((~pred & meas).sum())
        ba = 0.5 * (tp / (tp + fn) + tn / (tn + fp))
        out.append(f"{lab}  c={c}: TP {tp} FP {fp} TN {tn} FN {fn}  balanced accuracy {ba:.3f}")
    meas = r >= 1e-4
    pred = 1.26 * q.rho_S2 >= 1e-4
    st4 = q.stratum == "st4"
    out.append(f"  at rho=1e-4, c=1.26: measured yes {int(meas.sum())}, predicted yes {int(pred.sum())}, "
               f"agree {int((pred == meas).sum())} of {len(q)}; top margin band: "
               f"{int(((pred == meas) & st4).sum())} of {int(st4.sum())}")
text = "\n".join(out) + "\n"
print(text, end="")
(ROOT / "results/103_round3_first_look/first_look.txt").write_text(text)
