"""Round 4 design, scout "rule", step 2: how well does the text fix the round-4 radius?

DESIGN PHASE of round 4; development orbits only (r4_data.py); no neighbour is run.

For every in-scope development orbit (855: the six round-3 sets and the seven earlier development
sets) the radii of rule4.py are computed in these variants, and every number is written to
results/130_round4_design/rule/tolerance_per_orbit.csv (one row per orbit, named "<set>#<row>").

  bases        the registered cloud (256 directions per phase, seed 1) by four routes: the
               projector (no basis), the frozen SVD basis of round 3, a complete-QR basis, and a
               fixed matrix projected onto the space (smooth along the orbit)          [suffix _proj, _svd, _qr, _fix]
  text         the projector route with (a) the phase times interpolated in units of time and not
               in fractions of the period, (b) the integrator at tolerance 1e-15 and not 1e-18,
               (c) the starting state changed by a relative 1e-13                       [_tu, _tol15, _pert]
  sampling     other seeds (2 to 5) at 256 directions per phase; for the first 20 in-scope orbits
               of every set also 64 and 1,024 directions per phase with seeds 1 and 2: how far
               the registered number is from the value of an unlimited cloud, and what a code
               with its OWN directions would get                                         [_s2 .. _s5, _n64s1, ...]
  round 3      the round-3 construction (the same 128 directions at every second phase, and the
               dense reading: the same 512 at every phase), read in the three bases      [r3_*, r3d_*]
  closed forms rho_geo_mean, E_rms, kappa_1, kappa_2 (no cloud)

Run:  ../../../.env/bin/python -B r4_tolerance.py --workers 4
"""
import argparse
import math
import multiprocessing as mp
import time

import numpy as np
import pandas as pd

import r4_data as D
import rule4 as R

ROUTES = {"proj": "projector", "svd": "frozen_svd", "qr": "qr_complete", "fix": "fixed_projected"}
KEEP = ("rho_geo", "E_perp", "P", "rho_first", "rho_cov", "cap_binds")
N_SCAN_ROWS = 20             # the scan over the number of directions is made for the first 20 in-scope orbits of every set
_DIRS = {}


def r3_dirs(seed, n):
    if (seed, n) not in _DIRS:
        x = np.random.default_rng(list(seed)).standard_normal((n, 4))
        _DIRS[(seed, n)] = x / np.linalg.norm(x, axis=1)[:, None]
    return _DIRS[(seed, n)]


def rad(rec, s, wt, hull):
    tw = rec["twist"]
    return R.radii(s, wt, tw["omega"], tw["sigma"], tw["tau"], tw["action_unit"], rec["K"], rec["m"], hull)


def work(rec):
    row = {"key": rec["key"], "set": rec["set"], "family": rec["family"]}
    tw = rec["twist"]
    try:
        # ---- the registered recipe, timed from the stored state
        t0 = time.process_time()
        pd0 = R.phase_data(rec["orb"], tw["omega"])
        t1 = time.process_time()
        hull, n_turn = R.shape_hull(pd0)
        t2 = time.process_time()
        s, wt = R.mode_squares(pd0, R.N_DIR, R.SEED, "projector")
        t3 = time.process_time()
        base = rad(rec, s, wt, hull)
        t4 = time.process_time()
        row.update({"cpu_phase_data": t1 - t0, "cpu_hull": t2 - t1, "cpu_cloud": t3 - t2, "cpu_radii": t4 - t3,
                    "hull_vertices": len(hull), "turning_points": n_turn, "eig_miss": pd0["eig_miss"]})
        for k in KEEP:
            row[k + "_proj"] = base[k]
        for k in ("rho_geo_lo", "rho_geo_hi", "E_perp_lo", "E_perp_hi", "P_lo", "P_hi", "weight_positive_level", "cap_E",
                  "main_line", "main_line_order", "main_line_weight"):
            row[k] = base.get(k)
        row.update(R.closed_forms(pd0, tw["omega"], tw["sigma"], tw["tau"], tw["action_unit"], rec["K"], rec["m"], hull))
        # ---- bases
        for tag in ("svd", "qr", "fix"):
            s_, wt_ = R.mode_squares(pd0, R.N_DIR, R.SEED, ROUTES[tag])
            o = rad(rec, s_, wt_, hull)
            for k in KEEP:
                row[k + "_" + tag] = o[k]
        # ---- text: phase times, integrator tolerance, last digits of the state
        orb_p = dict(rec["orb"])
        rng = np.random.default_rng([130, 2, rec["row"], len(rec["key"])])
        orb_p["state0"] = (np.asarray(rec["orb"]["state0"]) * (1.0 + 1e-13 * rng.standard_normal(12))).tolist()
        for tag, kw, orb in (("tu", {"time_units": True}, rec["orb"]), ("tol15", {"tol": 1e-15}, rec["orb"]), ("pert", {}, orb_p)):
            pdv = R.phase_data(orb, tw["omega"], **kw)
            hv, _ = R.shape_hull(pdv)
            s_, wt_ = R.mode_squares(pdv, R.N_DIR, R.SEED, "projector")
            o = rad(rec, s_, wt_, hv)
            for k in ("rho_geo", "E_perp", "P"):
                row[k + "_" + tag] = o[k]
        # ---- sampling
        for seed in (2, 3, 4, 5):
            s_, wt_ = R.mode_squares(pd0, R.N_DIR, seed, "projector")
            o = rad(rec, s_, wt_, hull)
            for k in ("rho_geo", "E_perp", "P", "rho_first", "rho_cov"):
                row["%s_s%d" % (k, seed)] = o[k]
        for n in ((64, 1024) if rec["row"] < N_SCAN_ROWS else ()):
            for seed in (1, 2):
                s_, wt_ = R.mode_squares(pd0, n, seed, "projector", chunk=64 if n > 256 else 256)
                o = rad(rec, s_, wt_, hull)
                for k in ("rho_geo", "E_perp", "P"):
                    row["%s_n%ds%d" % (k, n, seed)] = o[k]
        # ---- the round-3 construction in three bases
        for name, seed, n, step in (("r3", (20261228, 1), 128, 2), ("r3d", (20261227, 1), 512, 1)):
            for tag in ("svd", "qr", "fix"):
                s_, wt_ = R.mode_squares_in_basis(pd0, r3_dirs(seed, n), ROUTES[tag], step)
                o = rad(rec, s_, wt_, hull)
                for k in ("rho_geo", "E_perp", "P"):
                    row["%s_%s_%s" % (name, k, tag)] = o[k]
        for k in ("P", "rho_geo", "E_perp", "P_dense", "rho_geo_dense", "E_perp_dense", "rho_first_prim", "rho_cov_c", "kappa_exact"):
            v = rec.get(k)
            row["reg_" + k] = float(v) if v is not None else math.nan
        row["status"] = "ok"
    except Exception as exc:  # noqa: BLE001
        row["status"] = "error " + repr(exc)[:300]
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0, help="first N orbits of every set only (trial runs)")
    ap.add_argument("--out", default=str(D.OUT / "tolerance_per_orbit.csv"))
    a = ap.parse_args()
    assert 1 <= a.workers <= 4
    recs = D.all_records()
    if a.limit:
        seen, keep = {}, []
        for r in recs:
            seen[r["set"]] = seen.get(r["set"], 0) + 1
            if seen[r["set"]] <= a.limit:
                keep.append(r)
        recs = keep
    t0 = time.time()
    with mp.Pool(a.workers) as pool:
        rows = pool.map(work, recs, chunksize=2)
    df = pd.DataFrame(rows)
    df.to_csv(a.out, index=False)
    print("orbits", len(df), "errors", int((df["status"] != "ok").sum()), "wall %.0f s" % (time.time() - t0))
    if (df["status"] != "ok").any():
        print(df.loc[df["status"] != "ok", ["key", "status"]].to_string())


if __name__ == "__main__":
    main()
