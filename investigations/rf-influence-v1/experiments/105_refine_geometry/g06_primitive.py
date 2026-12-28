"""DEVELOPMENT, exploratory. Step 6: is a record several circuits of a shorter orbit, and which
resonance lines are then lines of the shorter orbit?

Experiment 012 found that every record of liliao_large/roadmap_case1 is three circuits of a
shorter relative periodic orbit. For a record that is K circuits of a primitive orbit the stored
stability angles are K times those of the primitive orbit (modulo 1): omega_j = K omega'_j - m_j
with whole numbers m_j. A resonance line of the record, k . (omega + tau I) = n, is a line of the
same vector k of the primitive orbit only when n + k . m is a multiple of K; otherwise it is a
line of order K |k| of the primitive orbit, beyond the order cap.

For every development orbit this script integrates the first-order variational equations to
T/K for K = 1 .. 6 (reference state of prep.jsonl), and for each K
  * fits the rotation angle a_K that brings x(T/K) back to x(0) and stores the mismatch
    max(|dq| / ell, |dv| / u) (same body labels);
  * if the mismatch is below 1e-4 (the threshold of experiment 012), takes M_K = R(-a_K) Phi(T/K),
    applies it to the two mode vectors v_j of the record (eigenvectors of M_1) and reads
    mu'_j = <v_j, M_K v_j> / <v_j, v_j>, omega'_j = arg(mu'_j) / (2 pi), m_j = round(K omega'_j - omega_j).
prim_mult = the largest accepted K. Nothing is integrated for long and no neighbour is run.

Writes results/105_refine_geometry/primitive.csv (one row per set and orbit).
Run: nice -n 5 .env/bin/python experiments/105_refine_geometry/g06_primitive.py --workers 5
"""
import argparse
import math
import multiprocessing as mp
import time

import numpy as np
import pandas as pd

import g_lib as GL
from g_lib import M

KMAX = 6
TOL = 1e-4


def work(item):
    from rfi import dynamics as dyn
    orb, tw = item["orb"], item["twist"]
    masses = np.asarray(orb["masses"], dtype=float)
    x0 = np.asarray(orb["state0"], dtype=float)
    T, theta, ell, u = float(orb["period"]), float(orb["relative_rotation"]), float(orb["ell"]), float(orb["u"])
    omega = tw["omega"]
    times = sorted(set(1.0 / K for K in range(1, KMAX + 1)))
    ta = dyn.integrator(2, 1, 0, 1e-18)
    ta.time = 0.0
    ta.pars[:] = masses
    ta.state[:12] = x0
    ta.state[12:] = np.eye(12).ravel()
    res = np.asarray(ta.propagate_grid(np.array([0.0] + times) * T)[-1])[1:]
    at = {round(1.0 / t): (r[:12], r[12:].reshape(12, 12)) for t, r in zip(times, res)}
    scale = np.concatenate([np.full(6, ell), np.full(6, u)])
    zc0 = (x0 / scale).reshape(6, 2) @ np.array([1.0, 1j])
    # mode vectors of the record
    M1 = dyn.rotation_matrix(-theta, 2) @ at[1][1]
    ev, Vv = np.linalg.eig(M1)
    modes, used = [], set()
    for jm in range(2):
        target = np.exp(2j * np.pi * omega[jm])
        i = min((i_ for i_ in range(12) if i_ not in used), key=lambda i_: abs(ev[i_] - target))
        used.add(i)
        modes.append(Vv[:, i])
    out = {"set": item["set"], "orbit_id": orb["id"], "prim_mult": 1, "m_1": 0, "m_2": 0,
           "omega_prim_1": omega[0], "omega_prim_2": omega[1], "mode_residual": 0.0, "angle_defect": 0.0}
    for K in range(1, KMAX + 1):
        xk, Pk = at[K]
        zc = (xk / scale).reshape(6, 2) @ np.array([1.0, 1j])
        a = float(np.angle(np.sum(np.conj(zc0) * zc)))
        d = (dyn.rotation_matrix(-a, 2) @ xk - x0) / scale
        mis = float(np.abs(d).max())
        out[f"mismatch_K{K}"] = mis
        if K > 1 and mis < TOL:
            MK = dyn.rotation_matrix(-a, 2) @ Pk
            om_p, m, resid, defect = [], [], 0.0, 0.0
            for jm in range(2):
                v = modes[jm]
                mu = (np.conj(v) @ (MK @ v)) / (np.conj(v) @ v)
                resid = max(resid, float(np.linalg.norm(MK @ v - mu * v) / np.linalg.norm(v)))
                w = (np.angle(mu) / (2 * math.pi)) % 1.0
                mj = int(round(K * w - omega[jm]))
                defect = max(defect, abs(K * w - omega[jm] - mj))
                om_p.append(w)
                m.append(mj)
            out.update(prim_mult=K, m_1=m[0], m_2=m[1], omega_prim_1=om_p[0], omega_prim_2=om_p[1],
                       mode_residual=resid, angle_defect=defect, prim_rotation=a)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=GL.MAX_WORKERS)
    args = ap.parse_args()
    t0 = time.time()
    banned = M.test_orbit_ids()
    items = []
    for name in GL.SETS_USED:
        prep = M.prep_by_id(name)
        for o in M.orbit_list(name):
            assert o["id"] not in banned
            p = prep[o["id"]]
            items.append({"set": name, "orb": p["orb"], "twist": {k: p["twist"][k] for k in ("omega", "sigma")}})
    with mp.Pool(max(1, min(args.workers, GL.MAX_WORKERS))) as pool:
        rows = pool.map(work, items, chunksize=2)
    P = pd.DataFrame(rows)
    P.to_csv(GL.OUT / "primitive.csv", index=False)
    print(len(P), "orbits,", round(time.time() - t0), "s")
    print(P.groupby(["set", "prim_mult"]).size().to_string())
    multi = P[P["prim_mult"] > 1]
    if len(multi):
        print("multi-circuit records: largest mode residual", multi["mode_residual"].max(), "largest angle defect", multi["angle_defect"].max())
        print(multi.groupby(["set", "prim_mult", "m_1", "m_2"]).size().to_string())
        print(multi[[c for c in P.columns if c.startswith("mismatch")]].describe().loc[["min", "50%", "max"]].to_string())
    single = P[P["prim_mult"] == 1]
    print("single-circuit records: smallest mismatch at T/K, K = 2..6:",
          {K: float(single[f"mismatch_K{K}"].min()) for K in range(2, KMAX + 1)})


if __name__ == "__main__":
    main()
