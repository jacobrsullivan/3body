"""DEVELOPMENT, exploratory. Step 2: the two numbers of candidate `frac`, tuned on the opened family ONLY.

Candidate `frac`: a ray is lost at the smallest distance at which its action has reached
f12 times the action of a line of order 1 or 2, f3 times that of a line of order 3, or the
action of a line of order 4 itself. The predicted radius is the distance at which half of the
rays are lost. (f12, f3) minimise the mean of |log10(measured rho_50 / predicted)| over the
orbits of the opened family whose measured radius is inside the ladder (137 of 141), on the
grid GRID x GRID; ties go to the larger f12, then the larger f3 (nearer to "the line itself").
No orbit of another set is read by this script.

Writes results/105_refine_geometry/tuned.json (the two numbers, the grid, the loss surface).
Run: nice -n 5 .env/bin/python experiments/105_refine_geometry/g02_tune.py     (about 1 minute)
"""
import time

import numpy as np
import pandas as pd

import g_cands as GC
import g_geom as GG
import g_lib as GL
from g_lib import M

GRID = [0.10, 0.12, 0.15, 0.18, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50, 0.60, 0.70, 0.80, 1.00]


def main():
    t0 = time.time()
    D = pd.read_parquet(GL.MASTER / "dev_orbits.parquet")
    D = D[(D["set"] == "opened") & (D["rho50_code_v2_final"] == 0)].reset_index(drop=True)
    banned = M.test_orbit_ids()
    xi = GG.directions()
    per = []
    for _, r in D.iterrows():
        assert r["orbit_id"] not in banned
        cm = np.load(GL.CMODES / f"opened__{M.safe_name(r['orbit_id'])}.npz")
        inp = GC.orbit_inputs(r, cm)
        a, wt = GG.cloud(inp["c"], inp["w"], inp["sigma"], inp["U"], xi, GC.PHASE_STEP)
        lines = GG.resonance_lines(inp["omega"], inp["sigma"], inp["tau"] * inp["U"], 4, "both")
        lam = GG.lam_table(a, lines)
        order = np.array([ln["order"] for ln in lines])

        def mx(mask):
            return lam[:, mask].max(axis=1).astype(np.float32) if mask.any() else np.full(len(a), -np.inf, np.float32)
        per.append((mx(order <= 2), mx(order == 3), mx(order == 4), wt.astype(np.float64)))
    meas = np.log10(D["rho50_v2_final"].to_numpy())
    loss = np.full((len(GRID), len(GRID)), np.nan)
    med = np.full((len(GRID), len(GRID)), np.nan)
    for i, f12 in enumerate(GRID):
        for j, f3 in enumerate(GRID):
            lr = np.empty(len(per))
            for o, (m12, m3, m4, wt) in enumerate(per):
                level = np.maximum(np.maximum(m12 / f12, m3 / f3), m4)
                lr[o] = meas[o] - np.log10(GG._radius_from_lam(level, wt, 0.5))
            ok = np.isfinite(lr)
            loss[i, j] = np.mean(np.abs(lr[ok])) if ok.all() else np.inf
            med[i, j] = np.median(lr[ok])
    best = np.nanmin(loss)
    cand = [(GRID[i], GRID[j]) for i in range(len(GRID)) for j in range(len(GRID)) if loss[i, j] <= best + 1e-12]
    f12, f3 = max(cand)
    i, j = GRID.index(f12), GRID.index(f3)
    out = {"f12": f12, "f3": f3, "f4_fixed": 1.0, "loss_mean_abs_log10_ratio": float(best),
           "median_log10_ratio_at_best": float(med[i, j]), "n_orbits": int(len(per)), "grid": GRID,
           "loss_surface_rows_f12_cols_f3": loss.tolist(),
           "loss_at_f12_f3_equal_1": float(loss[-1, -1]),
           "fitted_on": "opened family only: orbits of liliao_large/nonhier135445 with rho50_code_v2_final == 0",
           "objective": "mean |log10(rho50_v2_final / predicted)|", "seconds": time.time() - t0}
    M.write_json(GL.OUT / "tuned.json", out)
    print("f12 =", f12, "f3 =", f3, "loss", round(best, 4), "median", round(med[i, j], 4),
          "| loss at (1, 1):", round(loss[-1, -1], 4), "|", round(time.time() - t0), "s")
    print("loss surface (rows f12, columns f3):")
    print(pd.DataFrame(loss, index=GRID, columns=GRID).round(3).to_string())


if __name__ == "__main__":
    main()
