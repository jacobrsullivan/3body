"""Experiment 130, scout "horizon", step 1c: does the change of the radius between 1,000 and
2,000 periods depend on how many turns the slower rhythm of the orbit makes within the horizon?
No integration. Reads inhand_orbits.csv (written by hz01_in_hand.py).

DEVELOPMENT PHASE of round 4. Exploratory.

"Turns": N x min(omega_j, 1 - omega_j) for N = 2,000 (column turns_min of the frozen tables; scope
condition 5 of PROTOCOL_ROUND3.md asks for at least 20).

Run:  .env/bin/python -B experiments/130_round4_design/horizon/hz01c_turns.py
Writes results/130_round4_design/horizon/inhand_turns.md and inhand_turns.json.
"""
from __future__ import annotations

import csv

import hz_lib as H
from hz_lib import np

BANDS = ((20, 50), (50, 100), (100, 300), (300, 2000))


def spearman(a, b):
    from scipy.stats import spearmanr
    r = spearmanr(a, b)
    return float(r[0])


def main():
    rows = [r for r in csv.DictReader(open(H.OUT / "inhand_orbits.csv")) if r["group"] == "in_scope" and r["dlog_1000_2000"] != ""]
    out = {"status": H.BANNER, "bands": {}, "spearman_dlog_against_turns": {}}
    md = ["# Change of the radius between 1,000 and 2,000 periods against the turns of the slower rhythm (hz01c_turns.py)", "", H.BANNER, "",
          "In-scope orbits with both radii inside the ladder. dlog = log10(rho_50 at 2,000 / rho_50 at 1,000).", "",
          "| Turns of the slower rhythm in 2,000 periods | Orbits | Sets (orbits) | Median dlog | Mean dlog | Share of orbits with a smaller radius at 2,000 |", "|---|---|---|---|---|---|"]
    for lo, hi in BANDS:
        sel = [r for r in rows if lo <= float(r["turns_min_2000"]) < hi]
        d = np.array([float(r["dlog_1000_2000"]) for r in sel])
        sets = {}
        for r in sel:
            sets[r["set"]] = sets.get(r["set"], 0) + 1
        out["bands"][f"{lo}-{hi}"] = {"n": len(sel), "sets": sets, "median": float(np.median(d)), "mean": float(d.mean()), "share_smaller": float((d < 0).mean())}
        md.append(f"| {lo} to {hi} | {len(sel)} | {', '.join(f'{k} {v}' for k, v in sets.items())} | {np.median(d):+.4f} | {d.mean():+.4f} | {(d < 0).mean():.2f} |")
    md += ["", "Rank correlation (Spearman) of dlog with the turns, inside each set:", ""]
    for s in H.SETS:
        sel = [r for r in rows if r["set"] == s]
        t = [float(r["turns_min_2000"]) for r in sel]
        d = [float(r["dlog_1000_2000"]) for r in sel]
        rho = spearman(t, d)
        out["spearman_dlog_against_turns"][s] = {"n": len(sel), "rho": rho, "turns_min": min(t), "turns_max": max(t)}
        md.append(f"- set {s}: {rho:+.2f} on {len(sel)} orbits (turns from {min(t):.0f} to {max(t):.0f})")
    H.write_json(H.OUT / "inhand_turns.json", out)
    (H.OUT / "inhand_turns.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
