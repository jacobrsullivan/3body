"""DEVELOPMENT, exploratory. Step 1: the mode projections c_j(phi) of every development orbit.

For a displacement d = rho B(phi) xi (xi a unit vector of R^4, B(phi) the frozen basis of the
reduced normal space at phase phi) the first-order normal-form amplitude of mode j is
z_j = rho xi . c_j(phi), with c_j(phi) = B(phi)^T Jhat Phi(phi T) v_j
(experiments/101_predictor_dev/README.md section 3.1). Experiment 104 stored only averages and
quantiles of |xi . c_j|^2. The geometry of this experiment needs the joint distribution of the two
mode actions over phase and direction, so c_j(phi) is computed again here and kept: same grid
(2,048 phases equally spaced in the stretched time, with weights), same mode vectors (eigenvectors
of M = R(-theta) Phi(T), normalised to Omega(a_j, b_j) = sigma_j / 2), same lines as steps A, B, D
of experiments/104_dev_master/m02_linear.py. One period of the first-order variational equations
per orbit; nothing is integrated for long and no neighbour is run.

Writes results/105_refine_geometry/cmodes/<set>__<id>.npz with c (2048, 2, 4) complex, w (2048)
weights, kappa_1, kappa_2, sigma (from M).
Run: nice -n 5 .env/bin/python experiments/105_refine_geometry/g01_cmodes.py --workers 5
"""
import argparse
import math
import multiprocessing as mp
import time

import numpy as np

import g_lib as GL
from g_lib import M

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


def mode_projections(orb, omega):
    """c (G, 2, 4) complex, phase weights w (G,), Krein signs from the monodromy matrix, kappa_1,
    kappa_2 of one orbit. orb: the record `orb` of prep.jsonl; omega: stored stability angles."""
    from rfi import dynamics as dyn
    from rfi import neighbourhood as nb
    masses = np.asarray(orb["masses"], dtype=float)
    x0 = np.asarray(orb["state0"], dtype=float)
    T, theta, ell, u = float(orb["period"]), float(orb["relative_rotation"]), orb["ell"], orb["u"]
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
    return {"c": c, "w": wg, "sigma": sig, "kappa_1": k1, "kappa_2": k2}


def work(item):
    t0 = time.process_time()
    orb, tw = item["orb"], item["twist"]
    r = mode_projections(orb, tw["omega"])
    stem = GL.CMODES / f"{item['set']}__{M.safe_name(orb['id'])}"
    np.savez_compressed(str(stem) + ".npz", c=r["c"], w=r["w"], kappa_1=r["kappa_1"], kappa_2=r["kappa_2"],
                        sigma=np.array(r["sigma"]), sigma_stored=np.array([int(s) for s in tw["sigma"]]))
    return item["set"], orb["id"], time.process_time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=GL.MAX_WORKERS)
    ap.add_argument("--sets", default=",".join(GL.SETS_USED))
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()
    GL.CMODES.mkdir(parents=True, exist_ok=True)
    banned = M.test_orbit_ids()
    items = []
    for name in args.sets.split(","):
        prep = M.prep_by_id(name)
        its = []
        for o in M.orbit_list(name):
            assert o["id"] not in banned, o["id"]
            p = prep[o["id"]]
            tw = p["twist"]
            assert tw["status"] == "ok"
            its.append({"set": name, "orb": p["orb"], "twist": {k: tw[k] for k in ("omega", "sigma", "tau", "action_unit")}})
        items += its[:args.limit] if args.limit else its
    todo = [it for it in items
            if not (GL.CMODES / f"{it['set']}__{M.safe_name(it['orb']['id'])}.npz").exists()]
    todo.sort(key=lambda it: -it["orb"]["steps_per_period"])
    print(len(items), "orbits,", len(todo), "to do", flush=True)
    t0, cpu = time.time(), 0.0
    with mp.Pool(max(1, min(args.workers, GL.MAX_WORKERS))) as pool:
        for i, (s, oid, c) in enumerate(pool.imap_unordered(work, todo, chunksize=1)):
            cpu += c
            if (i + 1) % 40 == 0 or i + 1 == len(todo):
                print(i + 1, "of", len(todo), round(time.time() - t0), "s wall", round(cpu), "s cpu", flush=True)


if __name__ == "__main__":
    main()
