"""EXPLORATORY (post hoc). Is the label 'departed' at small rho a property of the LINEARISED flow?

For each of the 141 linearly stable sampled orbits the first-order variational equations are
integrated once over one period (monodromy matrix M and the transition matrices Phi(t_i) on a grid
of G points). A displacement d0 at orbit phase phi then evolves, to first order, as
    delta(t_i + n T) = Phi(t_i) M^n Phi(phi T)^-1 d0,
and its "shape excursion" (distance of (r12, r13, r23) / ell from the reference curve, the
quantity of rfi.neighbourhood.shape_excursion) is, to first order, the norm of the component of
S(t_i) delta orthogonal to the tangent of the reference curve, S = d(shape)/d(state).
Linear amplification = max of that over [phi T, phi T + N T] / max over the first period.
The frozen label calls a neighbour 'departed' when the measured ratio exceeds 10 (30, 100).
Nothing nonlinear enters: the number is the same for every rho.

Two sets of draws per orbit:
  A. the 32 actual neighbours of rung 0 (rho = 1e-5), re-drawn with the frozen sampler, to compare
     neighbour by neighbour with the measured amplification stored by the frozen run;
  B. 512 fresh draws (seed 20261226; phase on the grid, direction uniform in the frozen normal
     basis), which give the orbit's predicted linear departure share without re-using the
     frozen run's random numbers.
Writes results/084_opening1_diagnosis/linear_departure.json. Workers: 2.
"""
import json
import multiprocessing as mp
import sys
import time

import numpy as np

import diag_lib as dl
from rfi import dynamics as dyn
from rfi import neighbourhood as nb

G = 32            # grid points per period
N = 2000
N_FRESH = 512
PAIRS = ((0, 1), (0, 2), (1, 2))


def shape_jac(x, ell):
    q = x[:6].reshape(3, 2)
    S = np.zeros((3, 12))
    for a, (i, j) in enumerate(PAIRS):
        d = q[i] - q[j]
        r = np.linalg.norm(d)
        S[a, 2 * i:2 * i + 2] = d / r
        S[a, 2 * j:2 * j + 2] = -d / r
    return S / ell


def field(x, masses):
    q, v = x[:6].reshape(3, 2), x[6:].reshape(3, 2)
    return np.concatenate([v.ravel(), nb.accelerations(q, np.asarray(masses, float)).ravel()])


def amplification(w0, phase, M, A, n_per=N):
    """w0: (D, 12) displacements carried back to t = 0; phase: (D,) in [0, 1). A: (G, 3, 12) =
    Q_i S_i Phi_i. Returns the linear amplification at horizons n_per / 2 and n_per, (D, 2)."""
    D = len(w0)
    first = np.zeros(D)
    run_half = np.zeros(D)
    run_full = np.zeros(D)
    gi = np.arange(G) / G
    w = w0.T.copy()                                   # (12, D)
    for n in range(n_per + 2):
        e = np.linalg.norm(np.einsum("gak,kd->gad", A, w), axis=1)      # (G, D)
        t = n + gi[:, None] - phase[None, :]          # time since the start of the run, in periods
        ok = t >= 0
        m1 = ok & (t < 1.0)
        mh = ok & (t <= n_per / 2)
        mf = ok & (t <= n_per)
        if m1.any():
            first = np.maximum(first, np.where(m1, e, 0.0).max(axis=0))
        if mh.any():
            run_half = np.maximum(run_half, np.where(mh, e, 0.0).max(axis=0))
        if mf.any():
            run_full = np.maximum(run_full, np.where(mf, e, 0.0).max(axis=0))
        w = M @ w
    return np.column_stack([run_half / first, run_full / first])


def work(p):
    orb, cfg = p["orb"], p["cfg"]
    t0 = time.process_time()
    masses = np.asarray(orb["masses"], float)
    x0 = np.asarray(orb["state0"], float)
    T, ell, u = orb["period"], orb["ell"], orb["u"]
    ta = dyn.integrator(2, 1, 0, 1e-18)
    ta.time = 0.0
    ta.pars[:] = masses
    ta.state[:12] = x0
    ta.state[12:] = np.eye(12).ravel()
    out = np.asarray(ta.propagate_grid(T * np.arange(G + 1) / G)[-1])
    X, Phi = out[:, :12], out[:, 12:].reshape(-1, 12, 12)
    M = Phi[G]
    A = np.zeros((G, 3, 12))
    for i in range(G):
        S = shape_jac(X[i], ell)
        c = S @ field(X[i], masses)
        nc = np.linalg.norm(c)
        Q = np.eye(3) - (np.outer(c, c) / nc ** 2 if nc > 0 else 0.0)
        A[i] = Q @ S @ Phi[i]
    res = {"id": orb["id"], "closure_M": float(np.abs(X[G] - x0).max())}
    # A. the actual neighbours of rung 0
    o3 = cfg["o3"]
    w0, ph, ks = [], [], []
    for k in range(int(o3["n_neighbours"])):
        x, info = nb.sample_neighbour(orb, o3["rho_ladder"][0], 0, k, o3["run"]["base_seed"], o3["run"]["phase_mode"])
        xb = nb.base_point(orb, info["phase"], o3["run"]["tol"])
        _, jac = dyn.flow_and_jacobian(x0, masses, info["phase"] * T, 2, o3["run"]["tol"])
        w0.append(np.linalg.solve(jac, x - xb))
        ph.append(info["phase"])
        ks.append(k)
    amp = amplification(np.array(w0), np.array(ph), M, A)
    res["actual"] = {"k": ks, "phase": ph, "amp_lin_1000": amp[:, 0].tolist(), "amp_lin_2000": amp[:, 1].tolist()}
    # B. fresh draws
    rng = np.random.default_rng([dl.SEED, p["index"]])
    gidx = rng.integers(0, G, N_FRESH)
    xi = rng.standard_normal((N_FRESH, 4))
    xi /= np.linalg.norm(xi, axis=1)[:, None]
    bases = {i: nb.normal_basis(X[i], masses, 2, ell, u) for i in set(gidx.tolist())}
    w0 = np.array([np.linalg.solve(Phi[i], bases[i] @ v) for i, v in zip(gidx, xi)])
    amps = []
    for b in range(0, N_FRESH, 128):
        amps.append(amplification(w0[b:b + 128], gidx[b:b + 128] / G, M, A))
    amps = np.concatenate(amps)
    a2 = amps[:, 1]
    res["fresh"] = {"n": N_FRESH, "amp_lin_2000_quantiles_5_25_50_75_95": np.percentile(a2, [5, 25, 50, 75, 95]).tolist(),
                    "share_above_10": float((a2 > 10).mean()), "share_above_30": float((a2 > 30).mean()),
                    "share_above_100": float((a2 > 100).mean()),
                    "share_above_10_N1000": float((amps[:, 0] > 10).mean()),
                    "max": float(a2.max())}
    res["cpu_seconds"] = time.process_time() - t0
    return res


def main():
    cfg = dl.cfg()
    prep = {r["id"]: r for r in dl.read_jsonl(dl.RUN / "prep.jsonl")}
    table = dl.load_table()
    items = [{"orb": prep[o["id"]]["orb"], "cfg": cfg, "index": o["index"]} for o in table if o["verdict"] == "stable"]
    if len(sys.argv) > 1:
        items = items[:int(sys.argv[1])]
    t0 = time.time()
    with mp.Pool(2) as pool:
        res = []
        for i, r in enumerate(pool.imap(work, items, chunksize=1)):
            res.append(r)
            if (i + 1) % 20 == 0:
                print(i + 1, "orbits", round(time.time() - t0), "s", flush=True)
    dl.write_json(dl.OUT / ("linear_departure.json" if len(sys.argv) == 1 else "linear_departure_test.json"),
                  {"G": G, "N": N, "n_fresh": N_FRESH, "seed": dl.SEED, "wall_seconds": time.time() - t0, "orbits": res})
    print("done", len(res), round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
