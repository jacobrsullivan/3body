"""Round 4 design, scout "rule", step 2c: the tolerance study repeated for the recommended primary.

DESIGN PHASE of round 4; development orbits only; no neighbour is run.

PU = min(rho_res, 1.41 / E_perp), rho_res = rho_geo with one fraction 1/4 for every order and
without the sign-definite lines (rule4.primary). For every in-scope development orbit:
  bases     256 directions per phase, seed 1, by the projector and by three bases
  sampling  seeds 2 to 5 at 256 directions per phase
  text      integrator tolerance 1e-15; starting state changed by a relative 1e-13
and, for the first 10 in-scope orbits of every set, 1,024 directions per phase: seeds 1, 2, 3 by
the projector and seed 1 by the frozen SVD basis.
Writes results/130_round4_design/rule/tolerance_pu_per_orbit.csv.

Run:  ../../../.env/bin/python -B r4_tolerance_pu.py --workers 4
"""
import argparse
import multiprocessing as mp
import time

import numpy as np
import pandas as pd

import r4_data as D
import rule4 as R

ROUTES = {"proj": "projector", "svd": "frozen_svd", "qr": "qr_complete", "fix": "fixed_projected"}
N_BIG_ROWS = 10


def one(rec, pdd, hull, n_dir, seed, route):
    tw = rec["twist"]
    s, wt = R.mode_squares(pdd, n_dir, seed, route, chunk=64 if n_dir > 256 else 256)
    return R.primary(s, wt, tw["omega"], tw["sigma"], tw["tau"], tw["action_unit"], rec["K"], rec["m"], hull)


def work(rec):
    row = {"key": rec["key"], "set": rec["set"]}
    try:
        tw = rec["twist"]
        t0 = time.process_time()
        pdd = R.phase_data(rec["orb"], tw["omega"])
        hull, _ = R.shape_hull(pdd)
        base = one(rec, pdd, hull, R.N_DIR, R.SEED, "projector")
        row["cpu_total"] = time.process_time() - t0
        for k in ("rho_res", "E_perp", "P", "cap_binds", "P_share_045", "P_share_055", "weight_reaching_a_line"):
            row[k + "_proj"] = base[k]
        for tag in ("svd", "qr", "fix"):
            o = one(rec, pdd, hull, R.N_DIR, R.SEED, ROUTES[tag])
            for k in ("rho_res", "E_perp", "P"):
                row[k + "_" + tag] = o[k]
        for seed in (2, 3, 4, 5):
            o = one(rec, pdd, hull, R.N_DIR, seed, "projector")
            for k in ("rho_res", "E_perp", "P"):
                row["%s_s%d" % (k, seed)] = o[k]
        orb_p = dict(rec["orb"])
        rng = np.random.default_rng([130, 2, rec["row"], len(rec["key"])])
        orb_p["state0"] = (np.asarray(rec["orb"]["state0"]) * (1.0 + 1e-13 * rng.standard_normal(12))).tolist()
        for tag, kw, orb in (("tol15", {"tol": 1e-15}, rec["orb"]), ("pert", {}, orb_p)):
            pdv = R.phase_data(orb, tw["omega"], **kw)
            hv, _ = R.shape_hull(pdv)
            o = one(rec, pdv, hv, R.N_DIR, R.SEED, "projector")
            for k in ("rho_res", "E_perp", "P"):
                row[k + "_" + tag] = o[k]
        if rec["row"] < N_BIG_ROWS:
            t1 = time.process_time()
            o = one(rec, pdd, hull, 1024, 1, "projector")
            row["cpu_cloud_1024"] = time.process_time() - t1
            for k in ("rho_res", "E_perp", "P"):
                row[k + "_n1024s1"] = o[k]
            for seed in (2, 3):
                o = one(rec, pdd, hull, 1024, seed, "projector")
                for k in ("rho_res", "E_perp", "P"):
                    row["%s_n1024s%d" % (k, seed)] = o[k]
            o = one(rec, pdd, hull, 1024, 1, "frozen_svd")
            for k in ("rho_res", "E_perp", "P"):
                row[k + "_n1024svd"] = o[k]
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
        rows = list(pool.imap(work, recs, chunksize=2))
    df = pd.DataFrame(rows)
    df.to_csv(D.OUT / "tolerance_pu_per_orbit.csv", index=False)
    print("orbits", len(df), "errors", int((df["status"] != "ok").sum()), "wall %.0f s" % (time.time() - t0))
    if (df["status"] != "ok").any():
        print(df.loc[df["status"] != "ok", ["key", "status"]].head().to_string())


if __name__ == "__main__":
    main()
