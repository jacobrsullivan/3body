"""Count behind one sentence of REPORT.md, section 4, first row (added 25 December 2026).

Of the sampled linearly stable orbits of the opened family: how many fail the outcome Y under
the frozen label, how many still fail with the departure condition switched off, and for how
many of the latter the measured radius is at or below the test distance 1e-4.

Run from the campaign folder:  .env/bin/python experiments/084_opening1_diagnosis/d09_radius_of_failures.py
Reads results/084_opening1_diagnosis/q1_linearly_stable_orbits.csv; writes
results/084_opening1_diagnosis/d09_radius_of_failures.txt. Exploratory, like all of experiment 084.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
q = pd.read_csv(ROOT / "results/084_opening1_diagnosis/q1_linearly_stable_orbits.csv")
f = q[q.Y_departure_off == 0]
rows = [
    ("sampled linearly stable orbits", len(q)),
    ("Y = 0 under the frozen label", int((q.Y_primary == 0).sum())),
    ("Y = 0 with the departure condition off", len(f)),
    ("of those: fail only through the departure condition", int((q.Y_primary == 0).sum()) - len(f)),
    ("of the Y_departure_off = 0 orbits: radius (departure off) <= 1e-4", int((f.rho50_departure_off <= 1e-4).sum())),
    ("of the Y_departure_off = 0 orbits: radius (frozen label) <= 1e-4", int((f.rho50_primary <= 1e-4).sum())),
]
text = "\n".join(f"{v:5d}  {k}" for k, v in rows) + "\n"
print(text, end="")
(ROOT / "results/084_opening1_diagnosis/d09_radius_of_failures.txt").write_text(text)
