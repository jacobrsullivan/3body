"""DEVELOPMENT, exploratory. Step 2: quantities of the linearised flow, per orbit and per neighbour.

For every linearly stable development orbit (reference state, scales and period from the stored
prep.jsonl, field "orb"; stability angles, Krein signs, twist matrix and U = T|H| from the stored
twist record) one worker call does the following. Steps A, B, D and E repeat
experiments/101_predictor_dev/p01_orbit_quantities.py line by line (same grids, same seeds), so
that kappa_exact and L can be compared with the values stored there; C and F are new.

  A. First-order variational equations over one period: x(t), Phi(t) on G = 2,048 phases equally
     spaced in the stretched time s (ds = dt / g, g = (sum over pairs of r_ij^-2)^(-3/4); weights
     proportional to g), on the uniform grid of 32 phases of experiment 084, and at the phase of
     every stored neighbour of the orbit. M = R(-theta) Phi(T).
  B. Mode vectors v_j = a_j + i b_j: eigenvector of M whose eigenvalue is nearest to
     exp(2 pi i omega_j), normalised to Omega(a_j, b_j) = sigma_j / 2,
     Omega(a, b) = sum_i m_i (a_q,i . b_v,i - a_v,i . b_q,i) = a^T Jhat b.
  C. Per neighbour (drawn again with the frozen sampler from base seed, orbit id, rung index and
     draw index k; the phase must equal the stored one): with x_b the base point, B(phi) the
     frozen basis of the reduced normal space at x_b, xi the unit direction of the draw,
         d_lin = rho B xi        (the displacement before the sampler's level-set correction)
         d     = x - x_b         (the displacement the run started from)
         z_j   = d^T Jhat Phi(phi T) v_j    (= Omega(Phi^-1 d, v_j); Phi is symplectic)
     |z_j|^2 is stored for d_lin ("lin": first order in rho, independent of the components of
     v_j along the flow and the rotation, because d_lin is tangent to the level set) and for d
     ("full"). The scale-free signed action is I_j = 2 pi sigma_j |z_j|^2 / U.
  D. kappa from the orbit alone: c_j(phi) = B(phi)^T Jhat Phi(phi T) v_j;
     kappa_j = phase average of |c_j|^2 / 4; kappa_exact = kappa_1 + kappa_2; 10 / 50 / 90 %
     points of |xi.c_1|^2, |xi.c_2|^2 and of their sum over the 2,048 phases (with their weights)
     and the fixed design of 512 directions (seed [20261227, 1]).
  E. L of experiment 084 (d01_linear_departure.py as re-implemented in p01): 512 fresh draws
     (seed sequence [20261226, index of the orbit in the full list of its set]; phase on the grid
     of 32; direction uniform in the frozen normal basis); for each, the largest first-order
     shape excursion (norm of the component of S Phi(t) M^n w0 orthogonal to the tangent of the
     reference shape curve, S = d(r12, r13, r23)/d(state) / ell) over the horizon divided by the
     largest over the first period; L = the median over the 512 draws, at the orbit's final
     horizon (and at its half horizon).
  F. mu (largest modulus of the eigenvalues of the reduced monodromy matrix,
     label_v2.orbit_context) and, for the neighbours for which experiment 100 stored no linear
     excursion (extended-ladder pilot of R3, the 8,000-period runs and the re-measurement of
     experiment 071) and for two neighbours per orbit as a check, the linear excursion of
     label_v2.linear_excursion at the spans asked for.

Writes results/104_dev_master/parts/linear/<set>__<id>.npz (arrays per draw) and .json.
Run:  nice -n 5 .env/bin/python experiments/104_dev_master/m02_linear.py --workers 5
Resumable: an orbit whose two part files exist is skipped.
"""
import argparse
import json
import math
import multiprocessing as mp
import time

import numpy as np

import m_lib as M

G = 2048
N_FINE = 32768
G_LIN = 32
N_DIR = 512
N_FRESH = 512
PAIRS = ((0, 1), (0, 2), (1, 2))
NEW_BASE_SEED_071 = 71000001     # experiments/071_regular_pilot_verify/v_common.py


def omega_matrix(masses):
    w = np.diag(np.repeat(np.asarray(masses, dtype=float), 2))
    z = np.zeros((6, 6))
    return np.block([[z, w], [-w, z]])


def wquantile(v, w, q):
    order = np.argsort(v)
    v, w = v[order], w[order]
    cw = np.cumsum(w) - 0.5 * w
    cw /= w.sum()
    return np.interp(q, cw, v)


def stretch_weight(q):
    r2 = np.stack([np.sum((q[..., j, :] - q[..., i, :]) ** 2, axis=-1) for i, j in PAIRS], axis=-1)
    return np.sum(1.0 / r2, axis=-1) ** (-0.75)


def shape_jac(x, ell):
    q = x[:6].reshape(3, 2)
    S = np.zeros((3, 12))
    for a, (i, j) in enumerate(PAIRS):
        d = q[i] - q[j]
        r = np.linalg.norm(d)
        S[a, 2 * i:2 * i + 2] = d / r
        S[a, 2 * j:2 * j + 2] = -d / r
    return S / ell


def lin_amplification(w0, phase, Mm, A, n_half, n_per):
    """Experiment 084, d01_linear_departure.amplification, at two horizons. Returns (D, 2)."""
    D = len(w0)
    first, run_h, run_f = np.zeros(D), np.zeros(D), np.zeros(D)
    gi = np.arange(G_LIN) / G_LIN
    w = w0.T.copy()
    for n in range(n_per + 2):
        e = np.linalg.norm(np.einsum("gak,kd->gad", A, w), axis=1)
        t = n + gi[:, None] - phase[None, :]
        ok = t >= 0
        m1, mh, mf = ok & (t < 1.0), ok & (t <= n_half), ok & (t <= n_per)
        if m1.any():
            first = np.maximum(first, np.where(m1, e, 0.0).max(axis=0))
        if mh.any():
            run_h = np.maximum(run_h, np.where(mh, e, 0.0).max(axis=0))
        if mf.any():
            run_f = np.maximum(run_f, np.where(mf, e, 0.0).max(axis=0))
        w = Mm @ w
    return np.column_stack([run_h / first, run_f / first])


def work(item):
    from rfi import dynamics as dyn
    from rfi import neighbourhood as nb
    import label_v2 as V2
    t0 = time.process_time()
    orb, tw, draws = item["orb"], item["twist"], item["draws"]
    stem = M.PARTS / "linear" / f"{item['set']}__{M.safe_name(orb['id'])}"
    out = {"id": orb["id"], "set": item["set"]}
    masses = np.asarray(orb["masses"], dtype=float)
    x0 = np.asarray(orb["state0"], dtype=float)
    T, theta, ell, u = float(orb["period"]), float(orb["relative_rotation"]), orb["ell"], orb["u"]
    omega, sigma_st, unit = tw["omega"], [int(s) for s in tw["sigma"]], float(tw["action_unit"])
    J = omega_matrix(masses)
    # ---- the stored neighbours, drawn again ----
    nd = len(draws)
    ph = np.empty(nd)
    xi = np.empty((nd, 4))
    for a, dr in enumerate(draws):
        rng = nb._rng(dr["base_seed"], orb["id"], dr["rho_index"], dr["k"])
        ph[a] = float(rng.random())
        v = rng.standard_normal(16)[:4]
        xi[a] = v / np.linalg.norm(v)
    # ---- A ----
    fine = dyn.propagate(x0, masses, T, 2, grid=T * np.arange(N_FINE + 1) / N_FINE)
    gf = stretch_weight(fine[:, :6].reshape(-1, 3, 2))
    sf = np.concatenate([[0.0], np.cumsum(0.5 * (1.0 / gf[1:] + 1.0 / gf[:-1]))]) / N_FINE
    treg = np.interp(np.arange(G) * sf[-1] / G, sf, np.arange(N_FINE + 1) / N_FINE)
    tl = np.arange(G_LIN + 1) / G_LIN
    times = np.concatenate([treg, tl, ph])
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
    Xl, Pl = X[G:G + G_LIN + 1], Phi[G:G + G_LIN + 1]
    Pd = Phi[G + G_LIN + 1:]
    wg = stretch_weight(Xg[:, :6].reshape(-1, 3, 2)) * sf[-1] / G
    out["grid_weight_sum"] = float(wg.sum())
    wg = wg / wg.sum()
    Mm = dyn.rotation_matrix(-theta, 2) @ Pl[G_LIN]
    out["closure"] = float(np.abs(dyn.rotation_matrix(-theta, 2) @ Xl[G_LIN] - x0).max())
    # ---- B ----
    ev, Vv = np.linalg.eig(Mm)
    modes, sig, mu_err, resid = [], [], [], []
    used = set()
    for jm in range(2):
        target = np.exp(2j * np.pi * omega[jm])
        i = min((i_ for i_ in range(12) if i_ not in used), key=lambda i_: abs(ev[i_] - target))
        used.add(i)
        v = Vv[:, i]
        s = float(v.real @ J @ v.imag)
        modes.append(v / math.sqrt(2.0 * abs(s)))
        sig.append(1 if s > 0 else -1)
        mu_err.append(float(abs(ev[i] - target)))
        resid.append(float(np.linalg.norm(Mm @ v - ev[i] * v) / np.linalg.norm(v)))
    out["sigma_from_M"] = sig
    out["sigma_equals_stored"] = bool(sig == sigma_st)
    out["eigenvalue_minus_stored_angle"] = mu_err
    out["eigen_residual"] = resid
    out["mode_cross_symplectic"] = float(abs(np.conj(modes[0]) @ J @ modes[1]))
    # ---- C ----
    z_lin = np.empty((nd, 2))
    z_full = np.empty((nd, 2))
    norm_d = np.empty(nd)
    lshift = np.empty(nd)
    phase_ok = np.zeros(nd, dtype=bool)
    lin_rows = []
    for a, dr in enumerate(draws):
        x, info = nb.sample_neighbour(orb, dr["rho"], dr["rho_index"], dr["k"], dr["base_seed"], "uniform")
        phase_ok[a] = (info["phase"] == ph[a]) and (dr["phase"] is None or info["phase"] == dr["phase"])
        xb = nb.base_point(orb, info["phase"])
        Bb = nb.normal_basis(xb, masses, 2, ell, u)
        d_lin = dr["rho"] * (Bb @ xi[a])
        d = x - xb
        for m in range(2):
            jpv = J @ (Pd[a] @ modes[m])
            z_lin[a, m] = abs(d_lin @ jpv) ** 2
            z_full[a, m] = abs(d @ jpv) ** 2
        norm_d[a] = info["norm"]
        lshift[a] = info["level_shift"]
        if dr["spans"]:
            lin = V2.linear_excursion(orb, x, info["phase"], dr["spans"])
            lin_rows += [(a, int(p), float(v)) for p, v in lin.items()]
    # ---- D ----
    c = np.empty((G, 2, 4), dtype=complex)
    for i in range(G):
        Bn = nb.normal_basis(Xg[i], masses, 2, ell, u)
        if Bn.shape[1] != 4:
            raise RuntimeError(f"normal space of dimension {Bn.shape[1]} at grid point {i}")
        for m in range(2):
            c[i, m] = Bn.T @ (J @ (Pg[i] @ modes[m]))
    k1phi = (np.abs(c[:, 0]) ** 2).sum(axis=1) / 4.0
    k2phi = (np.abs(c[:, 1]) ** 2).sum(axis=1) / 4.0
    rng = np.random.default_rng(M.SEED_DIRECTIONS)
    xid = rng.standard_normal((N_DIR, 4))
    xid /= np.linalg.norm(xid, axis=1)[:, None]
    amp = np.abs(np.einsum("gmk,dk->gmd", c, xid)) ** 2          # (G, 2, D): |xi . c_j|^2
    wall = np.repeat(wg[:, None], N_DIR, axis=1)
    w2 = wg[::2] / wg[::2].sum()
    q3 = np.array([0.1, 0.5, 0.9])
    out["kappa"] = {
        "kappa_1": float(k1phi @ wg), "kappa_2": float(k2phi @ wg), "kappa_exact": float((k1phi + k2phi) @ wg),
        "kappa_1_half_grid": float(k1phi[::2] @ w2), "kappa_2_half_grid": float(k2phi[::2] @ w2),
        "kappa_1_q10_q50_q90": wquantile(amp[:, 0].ravel(), wall.ravel(), q3).tolist(),
        "kappa_2_q10_q50_q90": wquantile(amp[:, 1].ravel(), wall.ravel(), q3).tolist(),
        "kappa_tot_q10_q50_q90": wquantile(amp.sum(axis=1).ravel(), wall.ravel(), q3).tolist(),
        "kappa_1_phi_min_max": [float(k1phi.min()), float(k1phi.max())],
        "kappa_2_phi_min_max": [float(k2phi.min()), float(k2phi.max())],
        "kappa_1_phi_q10_q50_q90": wquantile(k1phi, wg, q3).tolist(),
        "kappa_2_phi_q10_q50_q90": wquantile(k2phi, wg, q3).tolist()}
    # ---- E ----
    A = np.zeros((G_LIN, 3, 12))
    for i in range(G_LIN):
        xg = Xl[i]
        S = shape_jac(xg, ell)
        q_, v_ = xg[:6].reshape(3, 2), xg[6:].reshape(3, 2)
        fld = np.concatenate([v_.ravel(), nb.accelerations(q_, masses).ravel()])
        cc = S @ fld
        nc = np.linalg.norm(cc)
        Q = np.eye(3) - (np.outer(cc, cc) / nc ** 2 if nc > 0 else 0.0)
        A[i] = Q @ S @ Pl[i]
    rngl = np.random.default_rng([M.SEED_084, item["index"]])
    gidx = rngl.integers(0, G_LIN, N_FRESH)
    xil = rngl.standard_normal((N_FRESH, 4))
    xil /= np.linalg.norm(xil, axis=1)[:, None]
    bases = {i: nb.normal_basis(Xl[i], masses, 2, ell, u) for i in set(gidx.tolist())}
    w0 = np.array([np.linalg.solve(Pl[i], bases[i] @ v) for i, v in zip(gidx, xil)])
    n_per, n_half = int(item["n_final"]), int(item["n_half"])
    amps = np.concatenate([lin_amplification(w0[b:b + 128], gidx[b:b + 128] / G_LIN, Mm, A, n_half, n_per)
                           for b in range(0, N_FRESH, 128)])
    out["lin"] = {"n_final": n_per, "n_half": n_half, "L_final": float(np.median(amps[:, 1])),
                  "L_half": float(np.median(amps[:, 0])),
                  "L_final_q5_25_50_75_95": np.percentile(amps[:, 1], [5, 25, 50, 75, 95]).tolist(),
                  "share_above_10_final": float((amps[:, 1] > 10).mean()),
                  "share_above_10_half": float((amps[:, 0] > 10).mean())}
    # ---- F ----
    out["mu"] = V2.orbit_context(orb)["mu"]
    out["n_draws"] = nd
    out["n_phase_not_reproduced"] = int((~phase_ok).sum())
    out["cpu_seconds"] = time.process_time() - t0
    lin_rows = np.array(lin_rows, dtype=float).reshape(-1, 3)
    np.savez_compressed(str(stem) + ".npz", base_seed=np.array([d["base_seed"] for d in draws], dtype=np.int64),
                        rho_index=np.array([d["rho_index"] for d in draws], dtype=np.int64),
                        k=np.array([d["k"] for d in draws], dtype=np.int64),
                        rho=np.array([d["rho"] for d in draws]), phase=ph, phase_ok=phase_ok, xi=xi,
                        z_lin=z_lin, z_full=z_full, norm=norm_d, level_shift=lshift,
                        lin_draw=lin_rows[:, 0].astype(np.int64), lin_span=lin_rows[:, 1].astype(np.int64),
                        lin_L=lin_rows[:, 2])
    M.write_json(str(stem) + ".json", out)
    return item["set"], orb["id"], nd, out["cpu_seconds"]


def gather(name):
    """One item per linearly stable orbit of the set: the stored neighbours as draws
    (base seed, rung index, k) with the spans at which a linear excursion must be computed here."""
    cfg = M.set_cfg(name)
    seed_run = int(cfg["o3"]["run"]["base_seed"])
    seed_extra = int((cfg["o3"].get("extra") or {}).get("base_seed") or 0)
    prep = M.prep_by_id(name)
    orbits = {o["id"]: o for o in M.orbit_list(name)}
    draws = {oid: {} for oid in orbits}

    def add(oid, seed, r, spans=()):
        key = (seed, int(r["rho_index"]), int(r["k"]))
        d = draws[oid].setdefault(key, {"base_seed": seed, "rho_index": int(r["rho_index"]), "k": int(r["k"]),
                                        "rho": float(r["rho"]), "phase": r.get("phase"), "spans": set()})
        d["spans"] |= set(int(s) for s in spans)

    def alive(r, n):
        h = (r.get("horizons") or {}).get(str(n))
        return bool(h and h.get("alive"))

    n_check = {oid: 0 for oid in orbits}
    with open(M.SETS[name]["folder"] / "neighbours.jsonl") as fh:
        for line in fh:
            r = json.loads(line)
            oid = r["orbit"]
            if oid not in orbits:
                continue
            tag = r["id"].split("|")[1]
            seed = {"iso": seed_run, "isox": seed_extra}[tag]
            spans = ()
            o = orbits[oid]
            if n_check[oid] < 2 and alive(r, o["n_final"]):       # check against experiment 100
                spans = (o["n_half"], o["n_final"])
                n_check[oid] += 1
            add(oid, seed, r, spans)
    if name == "R3":
        for r in M.read_jsonl(M.D_PILOT):
            if r["orbit"] in orbits:
                add(r["orbit"], seed_run, r, [n for n in (1000, 2000) if alive(r, n)])
    if name.startswith("pilot"):
        for f in ("long_neighbours.jsonl", "long_y1_neighbours.jsonl"):
            for r in M.read_jsonl(M.V071 / f):
                if r["orbit"] in orbits:
                    add(r["orbit"], seed_run, r, [n for n in (4000, 8000) if alive(r, n)])
        for r in M.read_jsonl(M.V071 / "recompute_neighbours.jsonl"):
            if r["orbit"] not in orbits:
                continue
            tag = r["id"].split("|")[1]
            if tag == "R":         # reference state of the pilot (same scales), new seed
                add(r["orbit"], NEW_BASE_SEED_071, r, [n for n in (1000, 2000) if alive(r, n)])
            elif tag == "P":       # the pilot's own draws again
                add(r["orbit"], seed_run, r)
            # tag "C" (catalogue state, another reference orbit) is not recomputed
    items = []
    for oid, o in orbits.items():
        p = prep[oid]
        tw = p["twist"]
        assert tw["status"] == "ok", (name, oid, tw["status"])
        dl = [dict(d, spans=sorted(d["spans"])) for _, d in sorted(draws[oid].items())]
        items.append({"set": name, "orb": p["orb"], "index": o["index"], "n_final": o["n_final"], "n_half": o["n_half"],
                      "twist": {k: tw[k] for k in ("omega", "sigma", "tau", "action_unit")}, "draws": dl})
    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=M.MAX_WORKERS)
    ap.add_argument("--sets", default=",".join(M.SET_ORDER))
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()
    (M.PARTS / "linear").mkdir(parents=True, exist_ok=True)
    banned = M.test_orbit_ids()
    items = []
    for name in args.sets.split(","):
        its = gather(name)
        for it in its:
            assert it["orb"]["id"] not in banned, it["orb"]["id"]
        if args.limit:
            its = its[:args.limit]
        items += its
    todo = []
    for it in items:
        stem = M.PARTS / "linear" / f"{it['set']}__{M.safe_name(it['orb']['id'])}"
        if not (stem.with_name(stem.name + ".npz").exists() and stem.with_name(stem.name + ".json").exists()):
            todo.append(it)
    todo.sort(key=lambda it: -it["orb"]["steps_per_period"] * len(it["draws"]))
    print(len(items), "orbits,", len(todo), "to do,", sum(len(i["draws"]) for i in todo), "draws", flush=True)
    t0 = time.time()
    cpu = 0.0
    with mp.Pool(max(1, min(args.workers, M.MAX_WORKERS))) as pool:
        for i, (s, oid, n, c) in enumerate(pool.imap_unordered(work, todo, chunksize=1)):
            cpu += c
            if (i + 1) % 20 == 0 or i + 1 == len(todo):
                print(i + 1, "of", len(todo), round(time.time() - t0), "s wall", round(cpu), "s cpu", flush=True)


if __name__ == "__main__":
    main()
