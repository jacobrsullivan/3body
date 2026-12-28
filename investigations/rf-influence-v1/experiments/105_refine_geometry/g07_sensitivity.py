"""DEVELOPMENT, exploratory. Step 7 (diagnostic, NOT used for tuning): which fractions would each
set choose, and how much does the recommended candidate change when its numbers change?

For each scoring set (opened, R4, pilot2, R3, R2b_long) and each (f12, f3, f4) of a small grid the
candidate `frac_prim` is computed on a reduced cloud (every 8th phase, 64 directions; the tuned
candidate itself uses 1,024 phases x 128 directions) and the mean of |log10(measured /
predicted)| and the median of log10(measured / predicted) are stored. The numbers of the
candidate stay those of g02_tune.py (opened family only); this step only shows what the other
sets would have preferred.

Writes sensitivity.json and sensitivity.md. Run: nice -n 5 .env/bin/python experiments/105_refine_geometry/g07_sensitivity.py
"""
import itertools
import json
import time

import numpy as np
import pandas as pd

import g_cands as GC
import g_geom as GG
import g_lib as GL
import g_score as GS
from g_lib import M

F12 = [0.12, 0.18, 0.25, 0.35, 0.5, 0.7, 1.0]
F3 = [0.25, 0.35, 0.5, 0.7, 1.0]
F4 = [0.35, 0.5, 0.7, 1.0, 1.5, 3.0]
SETS = ("opened", "R4", "pilot2", "R3", "R2b_long")


def main():
    t0 = time.time()
    tuned = json.loads((GL.OUT / "tuned.json").read_text())
    D = pd.read_parquet(GL.MASTER / "dev_orbits.parquet")
    D = D[D["set"].isin(GL.SETS_USED)].reset_index(drop=True)
    D = D.merge(pd.read_csv(GL.OUT / "primitive.csv")[["set", "orbit_id", "prim_mult", "m_1", "m_2"]], on=["set", "orbit_id"])
    banned = M.test_orbit_ids()
    xi = GG.directions(64)
    out, md = {"grid": {"f12": F12, "f3": F3, "f4": F4}, "tuned": {k: tuned[k] for k in ("f12", "f3", "f4_fixed")}, "sets": {}}, []
    md += ["# Experiment 105: sensitivity of `frac_prim` to its numbers (DEVELOPMENT phase, diagnostic)", "",
           "Written by `experiments/105_refine_geometry/g07_sensitivity.py`. Not used for tuning. loss = mean |log10(measured / predicted)|, "
           "med = median log10(measured / predicted), on a reduced cloud (256 phases x 64 directions).", "",
           "| set | orbits | at the tuned numbers (f12, f3, f4) = (%.2f, %.2f, 1): loss / med | best of the grid: f12, f3, f4 | loss / med there | "
           "best f12 with f3, f4 as tuned | best f3 with f12, f4 as tuned | best f4 with f12, f3 as tuned (loss / med) |" % (tuned["f12"], tuned["f3"]),
           "|---|---|---|---|---|---|---|---|"]
    for name in SETS:
        m = GS.set_mask(D, name) & (D["rho50_code_v2_final"].to_numpy() == 0)
        per, meas = [], []
        for _, r in D[m].iterrows():
            assert r["orbit_id"] not in banned
            cm = np.load(GL.CMODES / f"{r['set']}__{M.safe_name(r['orbit_id'])}.npz")
            inp = GC.orbit_inputs(r, cm)
            a, wt = GG.cloud(inp["c"], inp["w"], inp["sigma"], inp["U"], xi, 8)
            lines = GG.resonance_lines(inp["omega"], inp["sigma"], inp["tau"] * inp["U"], 4, "both", inp["mult"], inp["m"])
            lam = GG.lam_table(a, lines)
            order = np.array([ln["order"] for ln in lines])
            mx = lambda mk: lam[:, mk].max(axis=1) if mk.any() else np.full(len(a), -np.inf)   # noqa: E731
            per.append((mx(order <= 2), mx(order == 3), mx(order == 4), wt))
            meas.append(np.log10(r["rho50_v2_final"]))
        meas = np.array(meas)
        res = {}
        for f12, f3, f4 in itertools.product(F12, F3, F4):
            lr = np.array([meas[o] - np.log10(GG._radius_from_lam(np.maximum(np.maximum(p[0] / f12, p[1] / f3), p[2] / f4), p[3], 0.5))
                           for o, p in enumerate(per)])
            res[(f12, f3, f4)] = (float(np.mean(np.abs(lr))), float(np.median(lr)))
        t = (tuned["f12"], tuned["f3"], 1.0)
        best = min(res, key=lambda k: res[k][0])
        b12 = min(F12, key=lambda f: res[(f, t[1], t[2])][0])
        b3 = min(F3, key=lambda f: res[(t[0], f, t[2])][0])
        b4 = min(F4, key=lambda f: res[(t[0], t[1], f)][0])
        out["sets"][name] = {"n": int(len(per)), "at_tuned": res[t], "best": list(best), "at_best": res[best],
                             "best_f12_given_tuned_others": b12, "best_f3_given_tuned_others": b3, "best_f4_given_tuned_others": b4,
                             "f4_profile_loss_med": {str(f): res[(t[0], t[1], f)] for f in F4},
                             "f12_profile_loss_med": {str(f): res[(f, t[1], t[2])] for f in F12},
                             "f3_profile_loss_med": {str(f): res[(t[0], f, t[2])] for f in F3}}
        md.append(f"| {name} | {len(per)} | {res[t][0]:.3f} / {res[t][1]:+.3f} | {best[0]}, {best[1]}, {best[2]} | {res[best][0]:.3f} / {res[best][1]:+.3f} | "
                  f"{b12} ({res[(b12, t[1], t[2])][0]:.3f}) | {b3} ({res[(t[0], b3, t[2])][0]:.3f}) | {b4} ({res[(t[0], t[1], b4)][0]:.3f} / {res[(t[0], t[1], b4)][1]:+.3f}) |")
    md += ["", "Profiles in f4 (f12, f3 as tuned): loss / med", "", "| set | " + " | ".join(f"f4 = {f}" for f in F4) + " |", "|---|" + "---|" * len(F4)]
    for name in SETS:
        pr = out["sets"][name]["f4_profile_loss_med"]
        md.append(f"| {name} | " + " | ".join(f"{pr[str(f)][0]:.3f} / {pr[str(f)][1]:+.3f}" for f in F4) + " |")
    md += ["", "Profiles in f12 (f3, f4 as tuned): loss / med", "", "| set | " + " | ".join(f"f12 = {f}" for f in F12) + " |", "|---|" + "---|" * len(F12)]
    for name in SETS:
        pr = out["sets"][name]["f12_profile_loss_med"]
        md.append(f"| {name} | " + " | ".join(f"{pr[str(f)][0]:.3f} / {pr[str(f)][1]:+.3f}" for f in F12) + " |")
    md += ["", "Profiles in f3 (f12, f4 as tuned): loss / med", "", "| set | " + " | ".join(f"f3 = {f}" for f in F3) + " |", "|---|" + "---|" * len(F3)]
    for name in SETS:
        pr = out["sets"][name]["f3_profile_loss_med"]
        md.append(f"| {name} | " + " | ".join(f"{pr[str(f)][0]:.3f} / {pr[str(f)][1]:+.3f}" for f in F3) + " |")
    md.append("")
    out["seconds"] = time.time() - t0
    M.write_json(GL.OUT / "sensitivity.json", out)
    (GL.OUT / "sensitivity.md").write_text("\n".join(md))
    print("\n".join(md))
    print(round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
