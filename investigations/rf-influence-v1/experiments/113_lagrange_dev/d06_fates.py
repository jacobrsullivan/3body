"""Experiment 113, step 6: what ends the lost neighbours physically?

DEVELOPMENT PHASE. For every linearly stable development orbit, the neighbours of the rungs
within half a decade of its measured rho_50 are integrated again from the same seeded starting
state (plain double-precision Taylor integration, tolerance 1e-18, 16 samples per period), up to
the stored end of the run (a neighbour that ended in a close approach or an escape is followed to
1/16 period before its stored end). Nothing is labelled here; the stored label is kept.

Recorded per neighbour, from the positions and velocities relative to the largest body:
  theta          angle at the largest body from the middle body to the smallest one, in degrees,
                 followed continuously. It is 60 on the orbit. Staying between 0 and 180 is a
                 tadpole-type libration; a passage through 180 is an exchange to the other
                 triangular configuration (horseshoe-type motion); a passage through 0 or 360
                 means the two smaller bodies passed each other.
  a_i, e_i       osculating semi-major axis and eccentricity of each smaller body about the
                 largest (two-body values with the mass sum of the pair).
  r23            distance of the two smaller bodies, in units of the triangle side (a = 1).
Stored: range of theta over the opening 50 periods and over the whole run, time of the earliest
passage through 180 and through 0 / 360, largest e_i and the time at which e_i exceeds 0.8,
smallest r23, range of a_i, values at the end.

Run from the campaign folder (resumable; about 4 minutes on 3 workers):
    nice -n 5 .env/bin/python -B experiments/113_lagrange_dev/d06_fates.py --workers 3
Writes results/113_lagrange_dev/dev_fates.jsonl.
"""
from __future__ import annotations

import argparse
import math
import time

import d_lib as D
from d_lib import np

SAMPLES = 16
BASE_SEED = 20261224
NEAR_DECADES = 0.5


def osculating(r, v, mu):
    eps = 0.5 * np.sum(v * v, axis=1) - mu / np.linalg.norm(r, axis=1)
    h = r[:, 0] * v[:, 1] - r[:, 1] * v[:, 0]
    a = -mu / (2.0 * eps)
    e = np.sqrt(np.maximum(0.0, 1.0 + 2.0 * eps * h * h / mu ** 2))
    return a, e


def work(jb):
    from rfi import dynamics as dyn
    from rfi import neighbourhood as nb
    t0 = time.process_time()
    orb = jb["orb"]
    D.guard_not_reserved(orb["id"])
    masses = np.asarray(orb["masses"], dtype=float)
    x, info = nb.sample_neighbour(orb, jb["rho"], jb["rho_index"], jb["k"], BASE_SEED, "uniform")
    assert info["phase"] == jb["phase"], jb["id"]
    t_stop = jb["t_end"] if jb["status"] == "completed" else max(1.0 / SAMPLES, jb["t_end"] - 1.0 / SAMPLES)
    n = int(math.floor(t_stop * SAMPLES))
    grid = orb["period"] * np.arange(n + 1) / SAMPLES
    arr = dyn.propagate(x, masses, 0.0, 2, grid=grid)
    out = {"id": jb["id"], "orbit": orb["id"], "rho_index": jb["rho_index"], "rho": jb["rho"], "k": jb["k"],
           "status": jb["status"], "t_end": jb["t_end"], "n_samples": int(len(arr))}
    if len(arr) < 2:
        out["error"] = "no trajectory"
        return out
    q = arr[:, :6].reshape(-1, 3, 2)
    v = arr[:, 6:].reshape(-1, 3, 2)
    r1, r2 = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]
    th = np.degrees(np.unwrap(np.arctan2(r2[:, 1], r2[:, 0]) - np.arctan2(r1[:, 1], r1[:, 0])))
    th = th - 360.0 * round((th[0] - 60.0) / 360.0)           # the branch that starts near 60 degrees
    t = np.arange(len(arr)) / SAMPLES
    n50 = min(len(arr), 50 * SAMPLES)
    r23 = np.linalg.norm(q[:, 2] - q[:, 1], axis=1)
    a1, e1 = osculating(r1, v[:, 1] - v[:, 0], masses[0] + masses[1])
    a2, e2 = osculating(r2, v[:, 2] - v[:, 0], masses[0] + masses[2])

    def first(mask):
        i = np.nonzero(mask)[0]
        return float(t[i[0]]) if len(i) else None

    out.update({
        "theta_start": float(th[0]), "theta_min": float(th.min()), "theta_max": float(th.max()), "theta_end": float(th[-1]),
        "theta_min_first50": float(th[:n50].min()), "theta_max_first50": float(th[:n50].max()),
        "t_first_theta_above_180": first(th > 180.0), "t_first_theta_outside_0_360": first((th < 0.0) | (th > 360.0)),
        "n_passages_through_180": int(np.sum(np.diff(np.sign(th - 180.0)) != 0)),
        "t_first_theta_below_30": first(th < 30.0),
        "r23_min": float(r23.min()), "r23_end": float(r23[-1]), "r23_max": float(r23.max()),
        "e2_max": float(e1.max()), "e3_max": float(e2.max()), "e2_first50_max": float(e1[:n50].max()),
        "e3_first50_max": float(e2[:n50].max()), "e2_end": float(e1[-1]), "e3_end": float(e2[-1]),
        "t_first_e2_above_0p8": first(e1 > 0.8), "t_first_e3_above_0p8": first(e2 > 0.8),
        "a2_min": float(a1.min()), "a2_max": float(a1.max()), "a3_min": float(a2.min()), "a3_max": float(a2.max()),
        "a2_end": float(a1[-1]), "a3_end": float(a2[-1]),
        "cpu": time.process_time() - t0})
    return out


def main():
    import pandas as pd
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    w = D.workers(a.workers)
    print(D.BANNER, flush=True)
    ot = pd.read_csv(D.OUT / "dev_orbit_table.csv")
    nt = pd.read_parquet(D.OUT / "dev_neighbour_table.parquet")
    prep = D.all_prep()
    todo = []
    for o in ot[(ot.verdict == "stable") & (ot.code == 0)].itertuples():
        g = nt[(nt.orbit == o.id) & (np.abs(np.log10(nt.rho / o.rho50)) <= NEAR_DECADES)]
        for r in g.itertuples():
            todo.append({"id": r.neighbour_id + "|fate", "orb": prep[o.id]["orb"], "rho": float(r.rho), "rho_index": int(r.rho_index),
                         "k": int(r.k), "phase": float(r.phase), "status": r.status, "t_end": float(r.t_end)})
    t0 = time.time()
    print(f"{len(todo)} neighbours, {w} workers", flush=True)
    info = D.jobs.run(work, todo, D.OUT / "dev_fates.jsonl", workers=w, log_every=1000)
    print("ran %d, skipped %d, failed %d, %.0f s" % (info["ran"], info["skipped"], len(info["failed_ids"]), time.time() - t0))


if __name__ == "__main__":
    main()
