"""DEVELOPMENT, exploratory. Step 1b: the stored excursion measurement applied to the LINEARISED motion.

d01_linear.py gives the first-order excursion. The stored excursion of a neighbour is not exactly
that: it is the distance of the sampled shape (r12, r13, r23) / ell from a polyline of 4,096 points
of the reference shape curve (rfi.neighbourhood.shape_excursion, reference_shape_curve), at the
strided samples of the run (16 per period). That measurement has a resolution floor (the sag of the
polyline, largest near close passages) and a ceiling (for a long orbit the nearest point of the
curve can lie on another loop). To compare like with like, this script moves each stored neighbour
with the linearised flow and scores the moved points with the SAME function, curve and sample
times (the construction of experiments/083_opening1_remeasure/departure_linear.py, extended to
orbits periodic up to a rotation, to a grid of time spans and to linearly unstable orbits):

    d(t0 + n T + j T / m) = Phi_j B c_n,   c_n = M_red^n c_0,   c_0 = B^T G d0,

t0 the base-point time, Phi_j the Jacobian of the flow from the base point over j / m of a period
(m = 16 strided samples per period), B the frozen basis of the reduced normal space at the base
point, G the metric of the scale-free norm, M_red = B^T G R(-theta) Phi_m B the reduced monodromy
matrix. Stored for P on PGRID:  L_P = largest distance from the polyline of x_ref + d over the
samples of the first P periods (in the units of the stored "excursion").  The iteration stops
when the reduced monodromy has grown displacements by 1e4 (mu ** n > 1e4); L_P beyond is inf.

Modes:
  main   every neighbour of neighbours_all.npz that reached the earlier horizon -> linear_obs_parts/,
         merged into linear_obs_all.npz
  long   the neighbours of neighbours_long.npz (8,000-period runs) -> linear_obs_long.npz

Run:  nice -n 5 .env/bin/python experiments/100_label_repair/d01b_linear_obs.py main --workers 6
"""
import argparse
import multiprocessing as mp
import time

import numpy as np

import lr_lib as L

PGRID = np.array([1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 25, 32, 40, 50, 62, 64, 71, 80, 100, 108, 125, 128, 143,
                  150, 160, 191, 200, 216, 250, 256, 300, 320, 382, 400, 500, 512, 640, 800, 1000, 1024, 1280,
                  1600, 2000, 2560, 3200, 4000, 5120, 6400, 8000])
GROWTH_STOP = 1e4


def linear_observed(orb, x, phase, n_periods, pgrid=PGRID):
    """L_P for one neighbour state x drawn at orbit phase `phase`. Returns (array over pgrid, mu):
    mu = largest modulus of the eigenvalues of the reduced monodromy matrix at the base point."""
    from rfi import dynamics as dyn
    from rfi import neighbourhood as nb
    masses = np.asarray(orb["masses"], float)
    T, ell, u = orb["period"], orb["ell"], orb["u"]
    s = int(orb["samples_per_period"])
    stride = max(1, s // 16)
    frac = np.arange(0, s, stride) / s                    # sample times within a period
    m = len(frac)
    g = nb.metric_diagonal(masses, 2, ell, u)
    xb = nb.base_point(orb, phase)
    ta = dyn.integrator(2, 1, 0, 1e-18)
    ta.time = 0.0
    ta.pars[:] = masses
    ta.state[:12] = xb
    ta.state[12:] = np.eye(12).ravel()
    arr = np.asarray(ta.propagate_grid(T * np.concatenate([frac, [1.0]]))[-1])
    X, Phi = arr[:, :12], arr[:, 12:].reshape(m + 1, 12, 12)
    B = nb.normal_basis(xb, masses, 2, ell, u)
    theta = float(orb.get("relative_rotation") or 0.0)
    Mred = B.T @ (g[:, None] * (dyn.rotation_matrix(-theta, 2) @ Phi[m] @ B))
    mu = float(np.abs(np.linalg.eigvals(Mred)).max())
    n_stop = int(n_periods)
    if mu > 1.0 and n_periods * np.log(mu) > np.log(GROWTH_STOP):
        n_stop = int(min(n_periods, max(1, np.ceil(np.log(GROWTH_STOP) / np.log(mu)))))
    c = np.empty((n_stop, B.shape[1]))
    c[0] = B.T @ (g * (x - xb))
    for n in range(1, n_stop):
        c[n] = Mred @ c[n - 1]
    PB = Phi[:m] @ B                                                   # (m, 12, nd)
    pts = X[None, :m, :] + np.einsum("jab,nb->nja", PB, c)             # (n_stop, m, 12)
    q = pts[..., :6].reshape(n_stop, m, 3, 2)
    shape = nb.pair_distances(q) / ell
    exc = nb.shape_excursion(shape.reshape(-1, 3), nb.reference_shape_curve(orb)).reshape(n_stop, m)
    run = np.maximum.accumulate(exc.max(axis=1))
    out = np.full(len(pgrid), np.nan)
    for j, p in enumerate(pgrid):
        if p <= n_stop:
            out[j] = run[p - 1]
        elif p <= n_periods:
            out[j] = np.inf
    return out, mu


def work(item):
    from rfi import neighbourhood as nb
    t0 = time.process_time()
    orb, rows = item["orb"], item["rows"]
    res = np.full((len(rows), len(PGRID)), np.nan)
    mus, bad = [], 0
    for a, r in enumerate(rows):
        x, info = nb.sample_neighbour(orb, r["rho"], r["rho_index"], r["k"], r["base_seed"], "uniform")
        if info["phase"] != r["phase"]:
            bad += 1
        res[a], mu = linear_observed(orb, x, info["phase"], item["n_final"])
        mus.append(mu)
    out = item["out"]
    np.savez_compressed(out, index=item["index"], nidx=np.array([r["nidx"] for r in rows], dtype=np.int64), L=res,
                        mu=np.array(mus), bad_phase=bad, cpu=time.process_time() - t0)
    return item["index"], len(rows), bad


def build_items(orbits, n, alive, parts, n_final_of):
    prep = {}
    for name in L.SETS:
        for r in L.read_jsonl(L.SETS[name] / "prep.jsonl"):
            if r.get("status") == "ok":
                prep[(name, r["id"])] = r["orb"]
    by = {}
    for i in np.nonzero(alive)[0]:
        by.setdefault(int(n["orbit"][i]), []).append(int(i))
    items = []
    for o in orbits:
        if o["index"] not in by:
            continue
        out = parts / f"{o['index']:04d}.npz"
        if out.exists():
            continue
        rows = [{"nidx": i, "rho": float(n["rho"][i]), "rho_index": int(n["rho_index"][i]), "k": int(n["k"][i]),
                 "base_seed": int(o["seeds"][str(int(n["seed_tag"][i]))]), "phase": float(n["phase"][i])}
                for i in by[o["index"]]]
        items.append({"index": o["index"], "orb": prep[(o["set"], o["id"])], "rows": rows,
                      "n_final": n_final_of(o), "out": str(out)})
    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("main", "long"))
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    assert 1 <= a.workers <= 6
    orbits = L.load_orbits()
    if a.mode == "main":
        n = L.load_neigh()
        alive, parts, merged = n["alive_m"], L.OUT / "linear_obs_parts", L.OUT / "linear_obs_all.npz"
        n_final_of = lambda o: o["n_final"]  # noqa: E731
    else:
        n = dict(np.load(L.OUT / "neighbours_long.npz", allow_pickle=False))
        alive, parts, merged = n["alive_1000"], L.OUT / "linear_obs_long_parts", L.OUT / "linear_obs_long.npz"
        n_final_of = lambda o: 8000  # noqa: E731
    parts.mkdir(parents=True, exist_ok=True)
    items = build_items(orbits, n, alive, parts, n_final_of)
    # long orbits first, so that the pool does not end on one slow job
    items.sort(key=lambda it: -len(it["rows"]) * it["orb"]["steps_per_period"])
    if a.limit:
        items = items[-a.limit:]
    print(len(items), "orbits to do,", sum(len(it["rows"]) for it in items), "neighbours", flush=True)
    t0 = time.time()
    if items:
        with mp.get_context("spawn").Pool(a.workers) as pool:
            for j, (idx, D, bad) in enumerate(pool.imap_unordered(work, items, chunksize=1)):
                if bad:
                    print("orbit", idx, "phase not reproduced for", bad, "neighbours", flush=True)
                if (j + 1) % 50 == 0:
                    print(j + 1, "orbits", round(time.time() - t0), "s", flush=True)
    print("done", round(time.time() - t0), "s", flush=True)
    Lobs = np.full((len(n["orbit"]), len(PGRID)), np.nan)
    mu = np.full(len(orbits), np.nan)
    mu_spread = np.zeros(len(orbits))
    bad = 0
    for o in orbits:
        f = parts / f"{o['index']:04d}.npz"
        if not f.exists():
            continue
        d = np.load(f)
        Lobs[d["nidx"]] = d["L"]
        if len(d["mu"]):
            mu[o["index"]] = float(np.max(d["mu"]))
            mu_spread[o["index"]] = float(np.max(d["mu"]) - np.min(d["mu"]))
        bad += int(d["bad_phase"])
    np.savez_compressed(merged, pgrid=PGRID, L=Lobs, mu=mu, mu_spread=mu_spread)
    print("merged", merged.name, "; neighbours whose phase was not reproduced:", bad)


if __name__ == "__main__":
    main()
