"""DEVELOPMENT, exploratory. Step 1: the mode projections c_j(phi) of every development orbit, so
that the action rays of the neighbours can be built from the orbit alone (no random draw of a
measurement is needed).

For each of the 441 (set, linearly stable orbit) rows of results/104_dev_master/dev_orbits.parquet
this repeats steps A, B and D of experiments/104_dev_master/m02_linear.py (themselves a copy of
experiments/101_predictor_dev/p01_orbit_quantities.py), same grids:

  A. first-order variational equations over one period on G = 2,048 phases equally spaced in the
     stretched time s (ds = dt / g, g = (sum over pairs of r_ij^-2)^(-3/4)), weights proportional
     to g; M = R(-theta) Phi(T);
  B. mode vectors v_j: eigenvector of M whose eigenvalue is nearest to exp(2 pi i omega_j),
     normalised to Omega(Re v_j, Im v_j) = sigma_j / 2;
  D. c_j(phi) = B(phi)^T Jhat Phi(phi T) v_j, B(phi) the frozen basis of the reduced normal space.

A displacement d = rho B(phi) xi (xi a unit vector of R^4) has |z_j|^2 = rho^2 |xi . c_j(phi)|^2.

Reads: prep.jsonl and the list file of the seven run folders (through experiments/104_dev_master/
m_lib.py, read-only; of the opened family only its sampled, linearly stable orbits).  Integrates
one period of the first-order variational equations per orbit; no neighbour is simulated.
Writes: results/105_refine_widths/design/<set>.npz (orbit_id, c as complex64 (n, G, 2, 4), weights
(n, G), kappa_1, kappa_2) and design_check.json.

Run:  nice -n 5 .env/bin/python experiments/105_refine_widths/w01_design.py --workers 5
"""
from __future__ import annotations

import argparse
import json
import math
import multiprocessing as mp
import sys
import time

import numpy as np

import w_lib as W

sys.path.insert(0, str(W.ROOT / "experiments" / "104_dev_master"))
import m_lib as M  # noqa: E402  (read-only helpers of experiment 104; sets sys.path for src/rfi)

G = 2048
N_FINE = 32768
PAIRS = ((0, 1), (0, 2), (1, 2))


def omega_matrix(masses):
    w = np.diag(np.repeat(np.asarray(masses, dtype=float), 2))
    z = np.zeros((6, 6))
    return np.block([[z, w], [-w, z]])


def stretch_weight(q):
    r2 = np.stack([np.sum((q[..., j, :] - q[..., i, :]) ** 2, axis=-1) for i, j in PAIRS], axis=-1)
    return np.sum(1.0 / r2, axis=-1) ** (-0.75)


def work(item):
    from rfi import dynamics as dyn
    from rfi import neighbourhood as nb
    t0 = time.process_time()
    orb, tw = item["orb"], item["twist"]
    masses = np.asarray(orb["masses"], dtype=float)
    x0 = np.asarray(orb["state0"], dtype=float)
    T, theta, ell, u = float(orb["period"]), float(orb["relative_rotation"]), orb["ell"], orb["u"]
    omega, sigma_st = tw["omega"], [int(s) for s in tw["sigma"]]
    J = omega_matrix(masses)
    fine = dyn.propagate(x0, masses, T, 2, grid=T * np.arange(N_FINE + 1) / N_FINE)
    gf = stretch_weight(fine[:, :6].reshape(-1, 3, 2))
    sf = np.concatenate([[0.0], np.cumsum(0.5 * (1.0 / gf[1:] + 1.0 / gf[:-1]))]) / N_FINE
    treg = np.interp(np.arange(G) * sf[-1] / G, sf, np.arange(N_FINE + 1) / N_FINE)
    times = np.concatenate([treg, [1.0]])
    tu, inv = np.unique(times, return_inverse=True)
    ta = dyn.integrator(2, 1, 0, 1e-18)
    ta.time = 0.0
    ta.pars[:] = masses
    ta.state[:12] = x0
    ta.state[12:] = np.eye(12).ravel()
    res = np.asarray(ta.propagate_grid(tu * T)[-1])
    full = res[inv]
    X, Phi = full[:, :12], full[:, 12:].reshape(-1, 12, 12)
    Xg, Pg = X[:G], Phi[:G]
    wg = stretch_weight(Xg[:, :6].reshape(-1, 3, 2)) * sf[-1] / G
    wg = wg / wg.sum()
    Mm = dyn.rotation_matrix(-theta, 2) @ Phi[G]
    ev, Vv = np.linalg.eig(Mm)
    modes, sig = [], []
    used = set()
    for jm in range(2):
        target = np.exp(2j * np.pi * omega[jm])
        i = min((i_ for i_ in range(12) if i_ not in used), key=lambda i_: abs(ev[i_] - target))
        used.add(i)
        v = Vv[:, i]
        s = float(v.real @ J @ v.imag)
        modes.append(v / math.sqrt(2.0 * abs(s)))
        sig.append(1 if s > 0 else -1)
    c = np.empty((G, 2, 4), dtype=complex)
    for i in range(G):
        Bn = nb.normal_basis(Xg[i], masses, 2, ell, u)
        if Bn.shape[1] != 4:
            raise RuntimeError(f"normal space of dimension {Bn.shape[1]} at grid point {i}")
        for m in range(2):
            c[i, m] = Bn.T @ (J @ (Pg[i] @ modes[m]))
    k1 = float(((np.abs(c[:, 0]) ** 2).sum(axis=1) / 4.0) @ wg)
    k2 = float(((np.abs(c[:, 1]) ** 2).sum(axis=1) / 4.0) @ wg)
    return {"set": item["set"], "id": orb["id"], "c": c.astype(np.complex64), "w": wg, "kappa_1": k1, "kappa_2": k2,
            "sigma_ok": sig == sigma_st, "cpu": time.process_time() - t0}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()
    out = W.OUT / "design"
    out.mkdir(parents=True, exist_ok=True)
    banned = W.test_ids()
    import pandas as pd
    df = pd.read_parquet(W.MASTER / "dev_orbits.parquet", columns=["set", "orbit_id", "kappa_1", "kappa_2"])
    items = []
    for name in W.SETS_ALL:
        prep = M.prep_by_id(name)
        ids = df.loc[df["set"] == name, "orbit_id"].tolist()
        for oid in ids:
            assert oid not in banned, oid
            p = prep[oid]
            tw = p["twist"]
            assert tw["status"] == "ok"
            items.append({"set": name, "orb": p["orb"], "twist": {k: tw[k] for k in ("omega", "sigma")}})
    if args.limit:
        items = items[:args.limit]
    items.sort(key=lambda it: -it["orb"]["steps_per_period"])
    print(len(items), "orbits", flush=True)
    t0 = time.time()
    res, cpu = {}, 0.0
    with mp.Pool(max(1, min(args.workers, 5))) as pool:
        for i, r in enumerate(pool.imap_unordered(work, items, chunksize=1)):
            res[(r["set"], r["id"])] = r
            cpu += r["cpu"]
            if (i + 1) % 40 == 0 or i + 1 == len(items):
                print(i + 1, "of", len(items), round(time.time() - t0), "s wall", round(cpu), "s cpu", flush=True)
    chk = {"n": len(res), "sigma_ok": int(sum(r["sigma_ok"] for r in res.values())), "wall_s": time.time() - t0,
           "cpu_s": cpu, "kappa_rel_diff_max": 0.0}
    for name in W.SETS_ALL:
        ids = [oid for oid in df.loc[df["set"] == name, "orbit_id"] if (name, oid) in res]
        if not ids:
            continue
        np.savez_compressed(out / f"{name}.npz", orbit_id=np.array(ids),
                            c=np.stack([res[(name, o)]["c"] for o in ids]),
                            w=np.stack([res[(name, o)]["w"] for o in ids]),
                            kappa_1=np.array([res[(name, o)]["kappa_1"] for o in ids]),
                            kappa_2=np.array([res[(name, o)]["kappa_2"] for o in ids]))
        sub = df[df["set"] == name].set_index("orbit_id")
        for o in ids:
            for kk in ("kappa_1", "kappa_2"):
                chk["kappa_rel_diff_max"] = max(chk["kappa_rel_diff_max"],
                                                abs(res[(name, o)][kk] / float(sub.loc[o, kk]) - 1))
    print(chk)
    if not args.limit:
        (W.OUT / "design_check.json").write_text(json.dumps(chk, indent=1))


if __name__ == "__main__":
    main()
