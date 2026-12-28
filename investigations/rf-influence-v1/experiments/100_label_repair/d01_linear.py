"""DEVELOPMENT, exploratory. Step 1: what the LINEARISED flow gives to each stored neighbour.

For every orbit of orbits.json the first-order variational equations are integrated once over
one period (states X_i and transition matrices Phi_i on G = 32 points, rfi.dynamics, tolerance
1e-18). M = R(-theta) Phi(T) is the monodromy matrix (theta: the orbit's relative rotation; 0 for
most sets). A displacement d0 at orbit phase phi evolves, to first order, as

    delta(i/G + n) = Phi_i M^n Phi(phi T)^-1 d0          (time in periods of the orbit),

and its first-order shape excursion is e = | Q_i S_i delta |, S_i = d((r12, r13, r23) / ell) /
d(state) at X_i, Q_i the projector orthogonal to the tangent of the reference shape curve. This
is the construction of experiments/084_opening1_diagnosis/d01_linear_departure.py, extended to
orbits that are periodic up to a rotation and to a grid of time spans.

For every stored neighbour that reached the earlier horizon, the neighbour is drawn again with
the frozen sampler (rfi.neighbourhood.sample_neighbour; the phase is checked against the stored
one) and its linear gain

    ell_P = (largest first-order excursion during the first P periods after the start) / rho

is stored for P on the grid PGRID (up to the orbit's final horizon). Nothing nonlinear enters
and no outcome of a neighbour run is used. Per orbit also: the moduli of the eigenvalues of the
reduced monodromy matrix B^T G M B (B: frozen normal basis at phase 0), and the same gains for 256
fresh draws (phase on the grid, direction uniform in the normal basis; seed lr_lib.SEED).

Writes results/100_label_repair/linear_parts/<orbit index>.npz (resumable) and, merged,
results/100_label_repair/linear_all.npz. Run:
    nice -n 5 .env/bin/python experiments/100_label_repair/d01_linear.py --workers 6
"""
import argparse
import multiprocessing as mp
import time

import numpy as np

import lr_lib as L

G = 32
N_FRESH = 256
PGRID = np.array([1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 25, 32, 40, 50, 62, 64, 71, 80, 100, 108, 125, 128, 143,
                  150, 160, 191, 200, 216, 250, 256, 300, 320, 382, 400, 500, 512, 640, 800, 1000, 1024, 1280,
                  1600, 2000])
PAIRS = ((0, 1), (0, 2), (1, 2))
PARTS = L.OUT / "linear_parts"


def shape_jac(x, ell):
    q = x[:6].reshape(3, 2)
    S = np.zeros((3, 12))
    for a, (i, j) in enumerate(PAIRS):
        d = q[i] - q[j]
        r = np.linalg.norm(d)
        S[a, 2 * i:2 * i + 2] = d / r
        S[a, 2 * j:2 * j + 2] = -d / r
    return S / ell


def orbit_tables(orb):
    """X (G+1, 12), Phi (G+1, 12, 12), M (12, 12), A (G, 3, 12) of one orbit."""
    from rfi import dynamics as dyn
    from rfi import neighbourhood as nb
    assert orb["dim"] == 2
    masses = np.asarray(orb["masses"], float)
    x0 = np.asarray(orb["state0"], float)
    T, ell = orb["period"], orb["ell"]
    ta = dyn.integrator(2, 1, 0, 1e-18)
    ta.time = 0.0
    ta.pars[:] = masses
    ta.state[:12] = x0
    ta.state[12:] = np.eye(12).ravel()
    out = np.asarray(ta.propagate_grid(T * np.arange(G + 1) / G)[-1])
    X, Phi = out[:, :12].copy(), out[:, 12:].reshape(-1, 12, 12).copy()
    theta = float(orb.get("relative_rotation") or 0.0)
    M = dyn.rotation_matrix(-theta, 2) @ Phi[G]
    A = np.zeros((G, 3, 12))
    for i in range(G):
        S = shape_jac(X[i], ell)
        q, v = X[i, :6].reshape(3, 2), X[i, 6:].reshape(3, 2)
        f = np.concatenate([v.ravel(), nb.accelerations(q, masses).ravel()])
        c = S @ f
        nc = np.linalg.norm(c)
        Q = np.eye(3) - (np.outer(c, c) / nc ** 2 if nc > 0 else 0.0)
        A[i] = Q @ S @ Phi[i]
    closure = float(np.abs(dyn.rotation_matrix(-theta, 2) @ X[G] - x0).max())
    return X, Phi, M, A, closure


def gains(w0, phase, M, A, n_per):
    """w0 (D, 12): displacements carried back to phase 0, per unit rho; phase (D,). Returns
    (D, len(PGRID)): largest first-order excursion in the first P periods after the start;
    nan for P above n_per."""
    D = len(w0)
    out = np.full((D, len(PGRID)), np.nan)
    want = {int(p): j for j, p in enumerate(PGRID) if p <= n_per}
    gi = (np.arange(G) / G)[:, None]
    hi = gi >= phase[None, :]                 # samples of step n that lie in period n after the start
    run = np.zeros(D)
    w = w0.T.copy()
    with np.errstate(over="ignore", invalid="ignore"):
        for n in range(n_per + 1):
            e = np.linalg.norm(np.einsum("gak,kd->gad", A, w), axis=1)       # (G, D)
            e = np.where(np.isfinite(e), e, np.inf)
            if n > 0:
                run = np.maximum(run, np.where(hi, 0.0, e).max(axis=0))       # completes period n - 1
                if n in want:
                    out[:, want[n]] = run
            run = np.maximum(run, np.where(hi, e, 0.0).max(axis=0))
            w = M @ w
            w = np.where(np.isfinite(w), w, np.inf)
    return out


def work(item):
    from rfi import dynamics as dyn
    from rfi import neighbourhood as nb
    t0 = time.process_time()
    orb, rows, index = item["orb"], item["rows"], item["index"]
    masses = np.asarray(orb["masses"], float)
    x0 = np.asarray(orb["state0"], float)
    T, ell, u = orb["period"], orb["ell"], orb["u"]
    X, Phi, M, A, closure = orbit_tables(orb)
    g = nb.metric_diagonal(masses, 2, ell, u)
    B0 = nb.normal_basis(x0, masses, 2, ell, u)
    lam_red = np.abs(np.linalg.eigvals(B0.T @ (g[:, None] * (M @ B0))))
    w0, ph, bad_phase, norm_dev = [], [], 0, 0.0
    for r in rows:
        x, info = nb.sample_neighbour(orb, r["rho"], r["rho_index"], r["k"], r["base_seed"], "uniform")
        if info["phase"] != r["phase"]:
            bad_phase += 1
        norm_dev = max(norm_dev, abs(info["norm"] / r["rho"] - 1.0))
        xb = nb.base_point(orb, info["phase"])
        if info["phase"] == 0.0:
            jac = np.eye(12)
        else:
            _, jac = dyn.flow_and_jacobian(x0, masses, info["phase"] * T, 2, 1e-18)
        w0.append(np.linalg.solve(jac, x - xb) / r["rho"])
        ph.append(info["phase"])
    rng = np.random.default_rng([L.SEED, index])
    gidx = rng.integers(0, G, N_FRESH)
    xi = rng.standard_normal((N_FRESH, 4))
    xi /= np.linalg.norm(xi, axis=1)[:, None]
    bases = {int(i): nb.normal_basis(X[i], masses, 2, ell, u) for i in set(gidx.tolist())}
    for i in bases:
        assert bases[i].shape[1] == 4, "reduced normal space is not 4-dimensional"
    wf = [np.linalg.solve(Phi[i], bases[int(i)] @ v) for i, v in zip(gidx, xi)]
    w_all = np.array(w0 + wf)
    ph_all = np.array(ph + list(gidx / G))
    n_per = int(item["n_final"])
    gn = np.concatenate([gains(w_all[b:b + 160], ph_all[b:b + 160], M, A, n_per) for b in range(0, len(w_all), 160)])
    D = len(rows)
    PARTS.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(PARTS / f"{index:04d}.npz", index=index, nidx=np.array([r["nidx"] for r in rows], dtype=np.int64),
                        gain=gn[:D], fresh=gn[D:], lam_red=lam_red, closure=closure, bad_phase=bad_phase,
                        norm_dev=norm_dev, cpu=time.process_time() - t0)
    return index, D, bad_phase, time.process_time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--merge-only", action="store_true")
    a = ap.parse_args()
    assert 1 <= a.workers <= 6
    orbits = L.load_orbits()
    n = L.load_neigh()
    if not a.merge_only:
        prep = {}
        for name in L.SETS:
            for r in L.read_jsonl(L.SETS[name] / "prep.jsonl"):
                if r.get("status") == "ok":
                    prep[(name, r["id"])] = r["orb"]
        alive = np.nonzero(n["alive_m"])[0]
        by = {}
        for i in alive:
            by.setdefault(int(n["orbit"][i]), []).append(int(i))
        items = []
        for o in orbits:
            if (PARTS / f"{o['index']:04d}.npz").exists():
                continue
            rows = [{"nidx": i, "rho": float(n["rho"][i]), "rho_index": int(n["rho_index"][i]), "k": int(n["k"][i]),
                     "base_seed": int(o["seeds"][str(int(n["seed_tag"][i]))] if isinstance(o["seeds"], dict) and
                                      str(int(n["seed_tag"][i])) in o["seeds"] else o["seeds"][int(n["seed_tag"][i])]),
                     "phase": float(n["phase"][i])} for i in by.get(o["index"], [])]
            items.append({"index": o["index"], "orb": prep[(o["set"], o["id"])], "rows": rows, "n_final": o["n_final"]})
        if a.limit:
            items = items[:a.limit]
        print(len(items), "orbits to do,", sum(len(it["rows"]) for it in items), "neighbours", flush=True)
        t0 = time.time()
        with mp.get_context("spawn").Pool(a.workers) as pool:
            for j, (idx, D, bad, cpu) in enumerate(pool.imap_unordered(work, items, chunksize=1)):
                if bad:
                    print("orbit", idx, "phase not reproduced for", bad, "neighbours", flush=True)
                if (j + 1) % 50 == 0:
                    print(j + 1, "orbits", round(time.time() - t0), "s", flush=True)
        print("done", round(time.time() - t0), "s", flush=True)
    # merge
    gain = np.full((len(n["orbit"]), len(PGRID)), np.nan, dtype=np.float64)
    fresh_q = np.full((len(orbits), 5, len(PGRID)), np.nan)
    lam_red = np.full((len(orbits), 4), np.nan)
    closure = np.full(len(orbits), np.nan)
    bad = 0
    missing = []
    for o in orbits:
        f = PARTS / f"{o['index']:04d}.npz"
        if not f.exists():
            missing.append(o["index"])
            continue
        d = np.load(f)
        gain[d["nidx"]] = d["gain"]
        with np.errstate(invalid="ignore"):
            fresh_q[o["index"]] = np.nanpercentile(np.where(np.isfinite(d["fresh"]), d["fresh"], 1e300), [50, 90, 95, 99, 100], axis=0)
        lam_red[o["index"]] = np.sort(d["lam_red"])
        closure[o["index"]] = float(d["closure"])
        bad += int(d["bad_phase"])
    np.savez_compressed(L.OUT / "linear_all.npz", pgrid=PGRID, gain=gain, fresh_q=fresh_q, lam_red=lam_red,
                        closure=closure)
    print("merged; orbits missing:", len(missing), "; neighbours whose phase was not reproduced:", bad)


if __name__ == "__main__":
    main()
