"""DEVELOPMENT, EXPLORATORY. Step 1: per-orbit quantities of the linearised flow that the rule
and its baselines need, for every linearly stable orbit with a computable twist (verdict
'stable', twist status 'ok') of the five data sets. Orbits of sealed subsets are not touched;
of the opened family only the 141 sampled linearly stable orbits are used.

For one orbit (reference state x0 at phase 0, period T, relative rotation theta, masses m_i,
scales ell and u of rfi.neighbourhood.prepare_orbit; everything read from the stored prep.jsonl):

  A. One integration of the first-order variational equations over [0, T] gives x(t) and
     Phi(t) = d x(t) / d x(0) on a grid of G = 2048 phases, on the uniform grid of 32 phases of
     experiment 084, and at the phases of the measurement's neighbours.  M = R(-theta) Phi(T)
     is the monodromy matrix.  The G phases are NOT uniform in time: the integrand of step E
     has narrow peaks at the close approaches of the orbit, so the phases are equally spaced in
     the stretched time s with ds = dt / g, g = (sum over pairs of r_ij^-2)^(-3/4) (about the
     3/2 power of the smallest pair distance), found from a first pass of the orbit on 32,768
     uniform points; the weight of grid point i in a phase average is proportional to g(x_i).
     Convergence is checked by repeating every average on every second grid point.
  B. Mode vectors from the orbit alone: for j = 1, 2 the eigenvector v_j = a_j + i b_j of M
     whose eigenvalue is nearest to exp(2 pi i omega_j) (omega_j the stored stability angles),
     normalised to Omega(a_j, b_j) = sigma_j / 2 with sigma_j = +-1,
     Omega(a, b) = sum_i m_i (a_q,i . b_v,i - a_v,i . b_q,i).  (The frozen conversion used the
     mode vectors stored by the normal-form code; these are the same up to a phase and to
     components along the flow and the rotation, which do not enter the amplitudes.)
  C. Amplitudes of a displacement d at phase phi: z_j = sigma_j (Omega(w, b_j) + i Omega(w, a_j))
     with w = Phi(phi T)^-1 d, so |z_j|^2 = |Omega(w, v_j)|^2.
  D. kappa of the DRAW (the definition of experiment 084 / frozen stage 'conversion'): the
     measurement's isotropic neighbours of the first seed stream are drawn again with the frozen
     sampler (nothing is integrated for long); kappa_draw = mean of (|z_1|^2 + |z_2|^2) / rho^2.
  E. kappa from the ORBIT ALONE: for d = rho B(phi) xi, B(phi) the frozen normal basis (12 x 4,
     orthonormal in the draw's norm) and xi uniform on the unit sphere of R^4,
         |z_j|^2 / rho^2 = |xi . c_j(phi)|^2,   c_j(phi) = B(phi)^T Jhat Phi(phi T) v_j,
     (Jhat the matrix of Omega), so the mean over xi is |c_j|^2 / 4 and
         kappa_exact = mean over phi of ( |c_1(phi)|^2 + |c_2(phi)|^2 ) / 4.
     Quantiles of kappa(phi, xi) = |xi.c_1|^2 + |xi.c_2|^2 over the G phases (with their
     weights) and a FIXED design of D = 512 directions (seed pred_lib.SEED, the same for every
     orbit): kappa_q50, kappa_q90 and a table of 199 quantiles.
  F. Frequency-map quantity (orbit alone): for the same (phi, xi), signed actions per unit rho^2
     Ihat_j = 2 pi sigma_j |xi.c_j|^2 and
         lam = max over resonances k of order <= 4 of ( (tau^T k) . Ihat ) / d_k,
     so that the normal-form frequencies of that neighbour reach a resonance of order <= 4 when
     rho^2 lam >= 1 (never when lam <= 0).  Quantile table of lam.
  G. Linear transient amplification of experiment 084 (d01_linear_departure.py, re-implemented;
     512 fresh draws, phase grid 32, seed sequence [20261226, index of the orbit in its set],
     horizon = the orbit's measurement horizon): its median is the baseline quantity L, its
     share above 10 the 'linear departure share'.

Writes results/101_predictor_dev/orbit_quantities.json. Workers: 6 at most (nice 5).
Usage:  p01_orbit_quantities.py [--sets opened,R4,...] [--limit N] [--workers W]
"""
import argparse
import json
import math
import multiprocessing as mp
import os
import time
import zlib

import numpy as np

import pred_lib as pl
from rfi import dynamics as dyn               # frozen, imported read-only
from rfi import neighbourhood as nb           # frozen, imported read-only

G = 2048                 # phase grid of the orbit-alone quantities (equally spaced in stretched time)
N_FINE = 32768           # uniform points of the first pass that builds the stretched time
G_LIN = 32               # phase grid of the linear amplification (as in experiment 084)
N_DIR = 512              # fixed directions on the unit sphere of R^4
N_FRESH = 512            # fresh draws of the linear amplification (as in experiment 084)
SEED_084 = 20261226      # seed of experiment 084, kept so that its numbers are reproduced
QGRID = np.arange(1, 200) / 200.0
PAIRS = ((0, 1), (0, 2), (1, 2))


def omega_matrix(masses):
    """Jhat with Omega(a, b) = a^T Jhat b (planar, 12 x 12)."""
    w = np.diag(np.repeat(np.asarray(masses, dtype=float), 2))
    z = np.zeros((6, 6))
    return np.block([[z, w], [-w, z]])


def resonance_list(omega, q=4):
    out = []
    for k1 in range(0, q + 1):
        for k2 in range(-q, q + 1):
            o = abs(k1) + abs(k2)
            if o == 0 or o > q or (k1 == 0 and k2 < 0):
                continue
            x = k1 * omega[0] + k2 * omega[1]
            out.append((k1, k2, round(x) - x))
    return out


def wquantile(v, w, q):
    """Weighted quantiles of v (weights w, not necessarily normalised) at the levels q."""
    order = np.argsort(v)
    v, w = v[order], w[order]
    cw = np.cumsum(w) - 0.5 * w
    cw /= w.sum()
    return np.interp(q, cw, v)


def stretch_weight(q):
    """g = (sum over pairs of r_ij^-2)^(-3/4) for positions q of shape (..., 3, 2)."""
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


def field(x, masses):
    q, v = x[:6].reshape(3, 2), x[6:].reshape(3, 2)
    return np.concatenate([v.ravel(), nb.accelerations(q, np.asarray(masses, float)).ravel()])


def lin_amplification(w0, phase, M, A, n_per):
    """Linear amplification of the shape excursion at horizon n_per (experiment 084, d01).
    w0: (D, 12) displacements carried back to t = 0; phase: (D,) on the grid; A: (G_LIN, 3, 12)."""
    D = len(w0)
    first = np.zeros(D)
    run = np.zeros(D)
    gi = np.arange(G_LIN) / G_LIN
    w = w0.T.copy()
    for n in range(n_per + 2):
        e = np.linalg.norm(np.einsum("gak,kd->gad", A, w), axis=1)
        t = n + gi[:, None] - phase[None, :]
        ok = t >= 0
        m1 = ok & (t < 1.0)
        mf = ok & (t <= n_per)
        if m1.any():
            first = np.maximum(first, np.where(m1, e, 0.0).max(axis=0))
        if mf.any():
            run = np.maximum(run, np.where(mf, e, 0.0).max(axis=0))
        w = M @ w
    return run / first


def work(item):
    orb, o = item["orb"], item["o"]
    out = {"id": orb["id"], "set": o["set"]}
    t0 = time.process_time()
    try:
        masses = np.asarray(orb["masses"], dtype=float)
        x0 = np.asarray(orb["state0"], dtype=float)
        T, theta, ell, u = float(orb["period"]), float(orb["relative_rotation"]), orb["ell"], orb["u"]
        omega, sigma_st, tau, unit = o["omega"], o["sigma"], np.asarray(o["tau"], dtype=float), float(o["action_unit"])
        J = omega_matrix(masses)
        # ---- the measurement's draw (first seed stream), redrawn with the frozen sampler ----
        draws = []
        for j, rho in enumerate(item["ladder"]):
            for k in range(item["n_neighbours"]):
                x, info = nb.sample_neighbour(orb, rho, j, k, item["base_seed"], "uniform")
                draws.append((j, k, rho, info["phase"], x))
        # ---- A. variational equations on the grid and at the draw's phases ----
        fine = dyn.propagate(x0, masses, T, 2, grid=T * np.arange(N_FINE + 1) / N_FINE)
        gf = stretch_weight(fine[:, :6].reshape(-1, 3, 2))
        sf = np.concatenate([[0.0], np.cumsum(0.5 * (1.0 / gf[1:] + 1.0 / gf[:-1]))]) / N_FINE     # s(t), t in periods
        treg = np.interp(np.arange(G) * sf[-1] / G, sf, np.arange(N_FINE + 1) / N_FINE)
        tl = np.arange(G_LIN + 1) / G_LIN
        tp = np.array([d[3] for d in draws])
        times = np.concatenate([treg, tl, tp])
        tu, inv = np.unique(times, return_inverse=True)       # strictly increasing, starts at 0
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
        Xd, Pd = X[G + G_LIN + 1:], Phi[G + G_LIN + 1:]
        wg = stretch_weight(Xg[:, :6].reshape(-1, 3, 2)) * sf[-1] / G      # weights of the phase average
        out["grid_weight_sum"] = float(wg.sum())                          # 1 up to the quadrature error
        out["grid_dt_max_over_min"] = float(wg.max() / wg.min())
        wg = wg / wg.sum()
        M = dyn.rotation_matrix(-theta, 2) @ Pl[G_LIN]
        out["closure"] = float(np.abs(dyn.rotation_matrix(-theta, 2) @ Xl[G_LIN] - x0).max())
        # ---- B. mode vectors from M ----
        ev, V = np.linalg.eig(M)
        modes, sig, mu_err, resid = [], [], [], []
        used = set()
        for jm in range(2):
            target = np.exp(2j * np.pi * omega[jm])
            cand = [i for i in range(12) if i not in used]
            i = min(cand, key=lambda i_: abs(ev[i_] - target))
            used.add(i)
            v = V[:, i]
            s = float(v.real @ J @ v.imag)
            sg = 1 if s > 0 else -1
            v = v / math.sqrt(2.0 * abs(s))
            modes.append(v)
            sig.append(sg)
            mu_err.append(float(abs(ev[i] - target)))
            resid.append(float(np.linalg.norm(M @ v - ev[i] * v) / np.linalg.norm(v)))
        out["sigma_from_M"] = sig
        out["sigma_equals_stored"] = bool(list(sig) == [int(s) for s in sigma_st])
        out["eigenvalue_minus_stored_angle"] = mu_err
        out["eigen_residual"] = resid
        out["mode_cross_symplectic"] = float(abs(np.conj(modes[0]) @ J @ modes[1]))
        Jv = [J @ m for m in modes]
        # ---- C, D. kappa of the draw ----
        rows = []
        for (j, k, rho, ph, x), xb, P in zip(draws, Xd, Pd):
            w = np.linalg.solve(P, x - xb)
            z2 = [abs(w @ Jv[m]) ** 2 for m in range(2)]
            rows.append([j, k, ph, z2[0], z2[1], rho])
        a = np.array(rows)
        kd = (a[:, 3] + a[:, 4]) / a[:, 5] ** 2
        out["draw"] = {"n": len(rows), "kappa_1": float(np.mean(a[:, 3] / a[:, 5] ** 2)),
                       "kappa_2": float(np.mean(a[:, 4] / a[:, 5] ** 2)), "kappa_tot": float(kd.mean()),
                       "kappa_median": float(np.median(kd)), "kappa_p05_p50_p95": np.percentile(kd, [5, 50, 95]).tolist(),
                       # the same without the rungs above 1e-3, where the draw's level-set
                       # correction (second order in rho) is no longer negligible
                       "kappa_tot_rho_le_1e-3": float(kd[a[:, 5] <= 1.0000001e-3].mean()),
                       "kappa_tot_by_rung": [float(kd[a[:, 0] == j].mean()) for j in range(len(item["ladder"]))]}
        # ---- E. kappa from the orbit alone ----
        c = np.empty((G, 2, 4), dtype=complex)
        for i in range(G):
            B = nb.normal_basis(Xg[i], masses, 2, ell, u)
            if B.shape[1] != 4:
                raise RuntimeError(f"normal space of dimension {B.shape[1]} at grid point {i}")
            # Omega(w, v) with w = Phi^-1 d equals Omega(d, Phi v) (Phi is symplectic for Omega),
            # so c_j = B^T Jhat Phi v_j.
            for m in range(2):
                c[i, m] = B.T @ (J @ (Pg[i] @ modes[m]))
        kphi = (np.abs(c) ** 2).sum(axis=(1, 2)) / 4.0          # kappa_tot(phi)
        k1phi = (np.abs(c[:, 0]) ** 2).sum(axis=1) / 4.0
        rng = np.random.default_rng([pl.SEED, 1])
        xi = rng.standard_normal((N_DIR, 4))
        xi /= np.linalg.norm(xi, axis=1)[:, None]
        amp = np.abs(np.einsum("gmk,dk->gmd", c, xi)) ** 2      # (G, 2, D): |xi . c_j|^2
        kall = amp.sum(axis=1)                                  # (G, D)
        wall = np.repeat(wg[:, None], N_DIR, axis=1)
        w2 = wg[::2] / wg[::2].sum()
        w4 = wg[::4] / wg[::4].sum()
        kq = wquantile(kall.ravel(), wall.ravel(), np.concatenate([[0.1, 0.5, 0.9], QGRID]))
        kq_half = wquantile(kall[::2].ravel(), wall[::2].ravel(), np.array([0.5, 0.9]))
        out["exact"] = {"kappa_tot": float(kphi @ wg), "kappa_1": float(k1phi @ wg),
                        "kappa_2": float((kphi - k1phi) @ wg),
                        "kappa_tot_half_grid": float(kphi[::2] @ w2),
                        "kappa_tot_quarter_grid": float(kphi[::4] @ w4),
                        "kappa_phi_min_max": [float(kphi.min()), float(kphi.max())],
                        "kappa_mean_of_design": float((kall * wall).sum() / N_DIR),
                        "kappa_q10": float(kq[0]), "kappa_q50": float(kq[1]), "kappa_q90": float(kq[2]),
                        "kappa_q50_half_grid": float(kq_half[0]), "kappa_q90_half_grid": float(kq_half[1]),
                        "kappa_quantiles": kq[3:].tolist()}
        # ---- F. frequency-map quantity ----
        res_list = resonance_list(omega)
        ihat = 2.0 * np.pi * amp * np.asarray(sig, dtype=float)[None, :, None]       # (G, 2, D)
        lam = np.full((G, N_DIR), -np.inf)
        for k1, k2, d in res_list:
            if d == 0.0:
                continue
            tk = tau.T @ np.array([k1, k2], dtype=float)
            lam = np.maximum(lam, (tk[0] * ihat[:, 0] + tk[1] * ihat[:, 1]) / d)
        lq = wquantile(lam.ravel(), wall.ravel(), np.concatenate([[0.1, 0.5, 0.9], QGRID]))
        out["fm"] = {"lam_q10": float(lq[0]), "lam_q50": float(lq[1]), "lam_q90": float(lq[2]),
                     "share_lam_positive": float(((lam > 0) * wall).sum() / N_DIR),
                     "lam_quantiles": lq[3:].tolist(),
                     "lam_q50_half_grid": float(wquantile(lam[::2].ravel(), wall[::2].ravel(), np.array([0.5]))[0])}
        # ---- G. linear transient amplification (experiment 084) ----
        A = np.zeros((G_LIN, 3, 12))
        for i in range(G_LIN):
            xg = Xl[i]
            S = shape_jac(xg, ell)
            cc = S @ field(xg, masses)
            nc = np.linalg.norm(cc)
            Q = np.eye(3) - (np.outer(cc, cc) / nc ** 2 if nc > 0 else 0.0)
            A[i] = Q @ S @ Pl[i]
        rngl = np.random.default_rng([SEED_084, o["index"]])
        gidx = rngl.integers(0, G_LIN, N_FRESH)
        xil = rngl.standard_normal((N_FRESH, 4))
        xil /= np.linalg.norm(xil, axis=1)[:, None]
        bases = {i: nb.normal_basis(Xl[i], masses, 2, ell, u) for i in set(gidx.tolist())}
        w0 = np.array([np.linalg.solve(Pl[i], bases[i] @ v) for i, v in zip(gidx, xil)])
        n_per = int(o["n_periods"])
        amps = np.concatenate([lin_amplification(w0[b:b + 128], gidx[b:b + 128] / G_LIN, M, A, n_per)
                               for b in range(0, N_FRESH, 128)])
        out["lin"] = {"n_periods": n_per, "amp_median": float(np.median(amps)),
                      "amp_q5_25_50_75_95": np.percentile(amps, [5, 25, 50, 75, 95]).tolist(),
                      "share_above_10": float((amps > 10).mean())}
        out["status"] = "ok"
    except Exception as exc:  # noqa: BLE001
        out["status"] = "error"
        out["error"] = repr(exc)[:400]
    out["cpu_seconds"] = time.process_time() - t0
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sets", default=",".join(pl.SET_ORDER))
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=pl.MAX_WORKERS)
    ap.add_argument("--out", default="orbit_quantities.json")
    args = ap.parse_args()
    try:
        os.nice(5)
    except OSError:
        pass
    workers = max(1, min(args.workers, pl.MAX_WORKERS))
    orbits = json.loads((pl.OUT / "orbits.json").read_text())
    items = []
    for name in args.sets.split(","):
        spec = pl.SETS[name]
        prep = {r["id"]: r for r in pl.read_jsonl(spec["folder"] / "prep.jsonl")}
        cu = json.loads((spec["folder"] / "config_used.json").read_text())
        cfg = cu.get("effective_config_080_layout") or cu["config"]
        use = [o for o in orbits if o["set"] == name and o["verdict"] == "stable" and o["twist_status"] == "ok"]
        if args.limit:
            use = use[:args.limit]
        for o in use:
            slim = {k: o[k] for k in ("set", "index", "omega", "sigma", "tau", "action_unit", "n_periods")}
            items.append({"orb": prep[o["id"]]["orb"], "o": slim, "ladder": [float(r) for r in cfg["o3"]["rho_ladder"]],
                          "n_neighbours": int(cfg["o3"]["n_neighbours"]), "base_seed": int(cfg["o3"]["run"]["base_seed"])})
    # long orbits first, so that the pool is balanced
    items.sort(key=lambda it: -it["orb"]["steps_per_period"])
    t0 = time.time()
    res = []
    with mp.Pool(workers) as pool:
        for i, r in enumerate(pool.imap_unordered(work, items, chunksize=1)):
            res.append(r)
            if (i + 1) % 25 == 0 or i + 1 == len(items):
                print(i + 1, "of", len(items), "orbits", round(time.time() - t0), "s", flush=True)
    res.sort(key=lambda r: (pl.SET_ORDER.index(r["set"]), r["id"]))
    bad = [r for r in res if r["status"] != "ok"]
    pl.write_json(pl.OUT / args.out, {
        "G": G, "N_fine": N_FINE, "G_lin": G_LIN, "n_directions": N_DIR, "n_fresh": N_FRESH, "seed_directions": [pl.SEED, 1],
        "seed_linear": SEED_084, "quantile_grid": QGRID.tolist(), "workers": workers,
        "wall_seconds": time.time() - t0, "cpu_seconds": float(sum(r["cpu_seconds"] for r in res)),
        "n_orbits": len(res), "n_errors": len(bad), "orbits": res})
    print("done", len(res), "orbits,", len(bad), "errors,", round(time.time() - t0), "s wall")
    for r in bad[:10]:
        print("ERROR", r["id"], r["error"])


if __name__ == "__main__":
    main()
