"""Round 4 design, scout "rule", step 3a: candidate radii of every development orbit.

DESIGN PHASE of round 4; development orbits only; no neighbour is run. Every comparison built on
this table is hindsight on development data.

For each of the 855 in-scope development orbits, with the registered cloud of rule4.py (256
directions per phase, seed 1, projector route), the level that half of the rays reach is computed
for several sets of resonance lines and several fractions, and with it E_perp. Written to
results/130_round4_design/rule/candidates_per_orbit.csv (rows named "<set>#<row>", no orbit id).

Line sets
    all      every line of order <= 4 of the primitive orbit (round 3)
    K        the lines that are not sign-definite: a line k is SIGN-DEFINITE when
             sigma_1 k_1 sigma_2 k_2 < 0 (both modes take part and their resonant exchange keeps
             |z_1|^2 / |k_1| + |z_2|^2 / |k_2| fixed, so neither amplitude can grow without the
             other falling); lines with k_1 = 0 or k_2 = 0 and lines with sigma_1 k_1 sigma_2 k_2 > 0
             are kept
    S        the single-mode lines only (k_1 = 0 or k_2 = 0)
Fractions (f_1 = f_2, f_3, f_4): the registered (0.25, 0.5, 1) and a small grid around it.
Columns: lam_<lines>_<f12>_<f3>_<f4> (the level; radius = level^(-1/2)), E_perp, E_rms, kappa_1,
kappa_2, rho_cov (nearest lines, fraction 1), the closed-form mean-ray levels, the sign pattern.

Run:  ../../../.env/bin/python -B r4_candidates.py --workers 4
"""
import argparse
import math
import multiprocessing as mp
import time

import numpy as np
import pandas as pd

import r4_data as D
import rule4 as R

FRACS = [(0.25, 0.5, 1.0), (1.0, 1.0, 1.0), (0.15, 0.5, 1.0), (0.4, 0.5, 1.0), (0.25, 1.0, 1.0), (0.25, 0.25, 1.0),
         (0.25, 0.5, 0.5), (0.5, 0.5, 1.0), (0.5, 1.0, 1.0)]
SHARES = (0.5, 0.45, 0.55)


def tag(f):
    return "_".join("%g" % v for v in f)


def work(rec):
    row = {"key": rec["key"], "set": rec["set"], "family": rec["family"], "rho50": rec["rho50"], "code": rec["code"]}
    try:
        tw = rec["twist"]
        om, sg, tau, U = tw["omega"], tw["sigma"], tw["tau"], tw["action_unit"]
        pdd = D.load_phase_data(rec)
        hull, n_turn = R.shape_hull(pdd)
        s, wt = R.mode_squares(pdd, R.N_DIR, R.SEED, "projector")
        pl = R.primitive_lines(om, rec["K"], rec["m"])
        sets = {"all": pl, "K": [l for l in pl if R.line_class(l[0], l[1], sg) != "definite"],
                "S": [l for l in pl if R.line_class(l[0], l[1], sg) == "single"]}
        k1, k2 = R.kappas(pdd)
        mean_ray = np.array([[k1, k2]])
        for name, lines in sets.items():
            for f in FRACS:
                fr = {1: f[0], 2: f[0], 3: f[1], 4: f[2]}
                if lines:
                    lev, _ = R.line_levels(s, om, sg, tau, U, lines, fr)
                    lam = R.weighted_levels(lev, wt, SHARES)
                    lm = float(R.line_levels(mean_ray, om, sg, tau, U, lines, fr)[0][0])
                else:
                    lam, lm = [-math.inf] * 3, -math.inf
                row["lam_%s_%s" % (name, tag(f))] = lam[0]
                if f == FRACS[0]:
                    row["lam_%s_hi" % name], row["lam_%s_lo" % name] = lam[1], lam[2]
                    row["lam_mean_%s" % name] = lm
        levc, _ = R.line_levels(s, om, sg, tau, U, R.nearest_lines(om), {1: 1.0, 2: 1.0, 3: 1.0, 4: 1.0})
        row["rho_cov"] = R.radius_of_level(R.weighted_level(levc, wt))
        exc = R.excursions(s, hull)
        e = R.weighted_levels(exc, wt, SHARES)
        row.update({"E_perp": e[0], "E_perp_hi": e[1], "E_perp_lo": e[2], "E_rms": float(R.excursions(mean_ray, hull)[0]),
                    "kappa_1": k1, "kappa_2": k2, "sigma_1": sg[0], "sigma_2": sg[1], "omega_1": om[0], "omega_2": om[1],
                    "K": rec["K"], "n_lines_all": len(pl), "n_lines_K": len(sets["K"]), "n_lines_S": len(sets["S"]),
                    "d_min_over_ell": rec["orb"]["d_min"] / rec["orb"]["ell"], "r_max_over_ell": rec["orb"]["r_max"] / rec["orb"]["ell"]})
        # the line that carries the level, for the two line sets
        for name in ("all", "K"):
            lines = sets[name]
            if not lines:
                continue
            fr = {1: 0.25, 2: 0.25, 3: 0.5, 4: 1.0}
            lev, which = R.line_levels(s, om, sg, tau, U, lines, fr)
            hi, lo = row["lam_%s_hi" % name], row["lam_%s_lo" % name]
            near = (lev >= lo) & (lev <= hi)
            if near.any():
                cnt = np.bincount(which[near], weights=wt[near], minlength=len(lines))
                i = int(np.argmax(cnt))
                row["main_%s" % name] = "%d,%d,%d" % lines[i][:3]
                row["main_%s_order" % name] = lines[i][4]
                row["main_%s_class" % name] = R.line_class(lines[i][0], lines[i][1], sg)
        for k in ("P", "rho_geo", "rho_S2", "rho_self", "rho_cov_c", "rho_cov_c_PE", "PN", "N3", "aLb", "X", "q_in", "q_out", "beta",
                  "e", "q", "mu", "L", "large_displacement", "level_shift_median_at_rung_nearest_P"):
            v = rec.get(k)
            row["reg_" + k if k in ("P", "rho_geo", "rho_S2", "rho_self", "rho_cov_c", "rho_cov_c_PE", "PN", "N3", "aLb") else k] = v
        row["status"] = "ok"
    except Exception as exc:  # noqa: BLE001
        row["status"] = "error " + repr(exc)[:300]
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    assert 1 <= a.workers <= 4
    recs = D.all_records()
    t0 = time.time()
    with mp.Pool(a.workers) as pool:
        rows = pool.map(work, recs, chunksize=4)
    df = pd.DataFrame(rows)
    df.to_csv(D.OUT / "candidates_per_orbit.csv", index=False)
    print("orbits", len(df), "errors", int((df["status"] != "ok").sum()), "wall %.0f s" % (time.time() - t0))
    if (df["status"] != "ok").any():
        print(df.loc[df["status"] != "ok", ["key", "status"]].head(20).to_string())


if __name__ == "__main__":
    main()
