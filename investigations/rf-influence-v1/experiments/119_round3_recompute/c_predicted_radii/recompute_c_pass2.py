#!/usr/bin/env python
"""Round 3, protocol 8.4 step 5 (c): SECOND PASS of the recomputation of the predicted radii.

Written AFTER the first pass (recompute_c.py, own_values.jsonl) was on disk with its SHA-256 and
AFTER the frozen files r3_predict.py, r3_candidates.py and r3_caps.py had been read to explain
the differences of the first pass.  What the first pass found: with the frozen basis function
`rfi.neighbourhood.normal_basis` evaluated on states that I had integrated myself, rho_geo, E_perp
and P differed from the script by up to 5.6e-3 (tolerance 1e-9), while kappa_exact and rho_S2
agreed to 2e-14.  Cause: my phase times differed from the pipeline's in the last bit (I
interpolated in units of time, the pipeline interpolates in fractions of the period and multiplies
by T), the states therefore differed by about 1e-16, and the frozen basis function turns such a
change into a rotation of order 1 of the basis (its eight conditions have equal singular values in
pairs and a four-fold one; rounding decides the basis of the null space).

This pass changes ONE thing in the method: the arithmetic of the phase times follows
r3_predict.mode_projections to the last bit (function `phase_times_pipeline` below; five lines,
re-typed from the frozen file).  Everything else is the code of the first pass, imported unchanged
from recompute_c.py.  It also adds diagnostic readings that explain the differences of the
variant "own basis" (see `diagnostics`).

Variants written per orbit:
  frozen   frozen normal_basis on the states of the pipeline's phase times   (tolerance 1e-9)
  own      own basis (seed matrix [119, 3]) on the same states               (tolerance 5 %)
Diagnostics per orbit (E_perp on the vertices of the upper convex hull of the shape points,
which gives the same maximum up to rounding):
  own_seed_<k>, k = 1..4      own basis from four other fixed seed matrices [119, 3, k]
  own_scrambled_<r>, r = 1..2 own basis (seed [119, 3]) turned at every phase by its own random
                              orthogonal 4 x 4 matrix (seed [119, 4, r]): a basis without any
                              relation between neighbouring phases, like the frozen one

Run:  PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B \
        experiments/119_round3_recompute/c_predicted_radii/recompute_c_pass2.py --workers 3
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recompute_c as rc  # noqa: E402

N_SEEDS = 4
N_SCRAMBLES = 2


def phase_times_pipeline(x0, m, T):
    """The phase times with the arithmetic of r3_predict.mode_projections: stretched time and
    interpolation in fractions of the period; the times are the sorted distinct fractions times T."""
    N, G = rc.N_STEPS, rc.N_PHASES
    fine = rc.dynamics.propagate(x0, m, T, rc.DIM, grid=T * np.arange(N + 1) / N)
    gf = rc.stretch(fine[:, :6].reshape(-1, 3, 2))
    sf = np.concatenate([[0.0], np.cumsum(0.5 * (1.0 / gf[1:] + 1.0 / gf[:-1]))]) / N
    treg = np.interp(np.arange(G) * sf[-1] / G, sf, np.arange(N + 1) / N)
    times = np.concatenate([treg, [1.0]])
    tu, inv = np.unique(times, return_inverse=True)
    return tu * T, inv, float(sf[-1])


def upper_hull(points):
    """Vertices of the upper convex hull of non-negative points (own code, monotone chain).  The
    largest a_1 h_1 + a_2 h_2 with a_1, a_2 >= 0 over the points is reached at one of them."""
    p = np.unique(np.asarray(points, dtype=float), axis=0)
    hull = []
    for x, y in p:
        while len(hull) >= 2:
            (x1, y1), (x2, y2) = hull[-2], hull[-1]
            if (x2 - x1) * (y - y1) - (y2 - y1) * (x - x1) >= 0.0:
                hull.pop()
            else:
                break
        hull.append((x, y))
    return np.array(hull)


def random_rotations(seed, n):
    """n orthogonal 4 x 4 matrices (QR of standard normal matrices, signs fixed)."""
    z = np.random.default_rng(seed).standard_normal((n, 4, 4))
    out = np.empty_like(z)
    for i in range(n):
        q, r = np.linalg.qr(z[i])
        out[i] = q * np.sign(np.diag(r))[None, :]
    return out


def readings(c1, c2, w, sigma, A_u, line_list, pts):
    a1, a2, wr = rc.rays(c1, c2, w)
    rg, level = rc.rho_geo(a1, a2, wr, sigma, A_u, line_list)
    ep, n_front = rc.e_perp(a1, a2, wr, pts)
    cap = rc.C_E / ep if ep > 0 and math.isfinite(ep) else None
    P = min(rg, cap) if cap is not None else None
    return {"rho_geo": rg, "level_lambda": level, "E_perp": ep, "cap_E": cap, "P": P,
            "cap_binds": bool(cap is not None and cap < rg), "n_front_points": n_front}


def compute_orbit(job):
    set_name, pos, row = job
    t0 = time.process_time()
    orb, tw = row["orb"], row["twist"]
    m = np.array(orb["masses"], dtype=float)
    x0 = np.array(orb["state0"], dtype=float)
    T, theta = float(orb["period"]), float(orb["relative_rotation"])
    ell, u = float(orb["ell"]), float(orb["u"])
    omega = [float(a) for a in tw["omega"]]
    sigma = [int(a) for a in tw["sigma"]]
    tau = np.array(tw["tau"], dtype=float)
    A_u = float(tw["action_unit"])
    G = rc.N_PHASES
    out = {"set": set_name, "position_among_in_scope": pos, "orbit_id": row["id"]}

    times, inv, s_total = phase_times_pipeline(x0, m, T)
    Xu, Phiu = rc.states_and_jacobians(x0, m, times)
    Xall, Phiall = Xu[inv], Phiu[inv]
    X, Phi, PhiT = Xall[:G], Phiall[:G], Phiall[G]
    gph = rc.stretch(X[:, :6].reshape(-1, 3, 2))
    w = gph / gph.sum()

    # how far the phase times of the first pass were from these
    t_first, _ = rc.phase_times(x0, m, T)
    t_pipe = (times[inv])[:G]
    out["phase_times"] = {"n_distinct_times": int(len(times)),
                          "n_times_differing_from_first_pass": int(np.sum(t_first != t_pipe)),
                          "largest_difference_over_T": float(np.max(np.abs(t_first - t_pipe)) / T)}

    M = rc.rot_state(-theta) @ PhiT
    vs, vinfo = rc.mode_vectors(M, m, omega)
    J = rc.omega_matrix(m)
    PhiV1, PhiV2 = Phi @ vs[0], Phi @ vs[1]
    JPhiV1, JPhiV2 = PhiV1 @ J.T, PhiV2 @ J.T
    K, mK, ktable, kres = rc.cover_A(x0, m, T, ell, u, vs, omega)
    line_list = rc.lines(omega, tau, A_u, K, mK)
    pts, n_turn = rc.shape_points(X, PhiV1, PhiV2, m, ell)
    out["common"] = {"stretched_period_over_T": s_total, "mode_vectors": vinfo,
                     "K": K, "m_mod_K": mK, "m_residual": kres, "n_lines": len(line_list),
                     "E_perp_turning_points": n_turn, "n_shape_points": int(len(pts))}

    def projections(basis_of):
        c1 = np.empty((G, 4), dtype=complex)
        c2 = np.empty((G, 4), dtype=complex)
        for g in range(G):
            B = basis_of(g)
            c1[g] = B.T @ JPhiV1[g]
            c2[g] = B.T @ JPhiV2[g]
        return c1, c2

    def kappas(c1, c2):
        k1 = float(np.sum(w * np.sum(np.abs(c1) ** 2, axis=1)) / 4.0)
        k2 = float(np.sum(w * np.sum(np.abs(c2) ** 2, axis=1)) / 4.0)
        return k1, k2

    seed0 = np.random.default_rng(rc.OWN_SEED).standard_normal((12, 4))
    variants = {}
    c_own = None
    for name in ("own", "frozen"):
        if name == "own":
            c1, c2 = projections(lambda g: rc.own_normal_basis(X[g], m, ell, u, seed0))
            c_own = (c1, c2)
        else:
            c1, c2 = projections(lambda g: rc.frozen_normal_basis(X[g], m, rc.DIM, ell, u))
        k1, k2 = kappas(c1, c2)
        rs2, S2, pair = rc.rho_S2(omega, sigma, tau, A_u, k1 + k2)
        v = {"kappa_1": k1, "kappa_2": k2, "kappa_exact": k1 + k2, "rho_S2": rs2, "S2": S2, "S2_pair": pair}
        v.update(readings(c1, c2, w, sigma, A_u, line_list, pts))
        variants[name] = v
    out["variants"] = variants

    # ---- diagnostics (not compared with a tolerance)
    hull = upper_hull(rc.pareto_front(pts))
    diag = {}
    # the hull reading of the two main variants, to show that the hull changes nothing
    a1, a2, wr = rc.rays(c_own[0], c_own[1], w)
    diag["own_E_perp_on_hull"] = rc.e_perp(a1, a2, wr, hull)[0]
    for k in range(1, N_SEEDS + 1):
        sm = np.random.default_rng(rc.OWN_SEED + [k]).standard_normal((12, 4))
        c1, c2 = projections(lambda g, sm=sm: rc.own_normal_basis(X[g], m, ell, u, sm))
        r = readings(c1, c2, w, sigma, A_u, line_list, hull)
        diag[f"own_seed_{k}"] = {q: r[q] for q in ("rho_geo", "E_perp", "P", "cap_binds")}
    for r_ in range(1, N_SCRAMBLES + 1):
        rot = random_rotations([119, 4, r_], G)
        c1 = np.einsum("gi,gij->gj", c_own[0], rot)       # basis B R_g  ->  c R_g
        c2 = np.einsum("gi,gij->gj", c_own[1], rot)
        r = readings(c1, c2, w, sigma, A_u, line_list, hull)
        diag[f"own_scrambled_{r_}"] = {q: r[q] for q in ("rho_geo", "E_perp", "P", "cap_binds")}
    out["diagnostics"] = diag
    out["cpu_seconds"] = time.process_time() - t0
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--sets", default=",".join(rc.SETS))
    ap.add_argument("--n", type=int, default=rc.N_EARLIEST)
    ap.add_argument("--out", default=str(rc.OUT / "own_values_pass2.jsonl"))
    args = ap.parse_args()
    if not 1 <= args.workers <= 3:
        raise SystemExit("--workers must be 1, 2 or 3")
    out_path = Path(args.out)
    if out_path.exists():
        raise SystemExit(f"{out_path} exists: refused (nothing is overwritten)")
    jobs = []
    for s in args.sets.split(","):
        ids, _ = rc.earliest_in_scope(s, args.n)
        rows = rc.prep_rows(s, ids)
        jobs += [(s, pos, rows[oid]) for pos, oid in enumerate(ids)]
    import multiprocessing as mp
    results = []
    if args.workers == 1:
        for j in jobs:
            results.append(compute_orbit(j))
            print(results[-1]["set"], results[-1]["orbit_id"], f"{results[-1]['cpu_seconds']:.1f}s", flush=True)
    else:
        with mp.get_context("spawn").Pool(args.workers) as pool:
            for r in pool.imap(compute_orbit, jobs, chunksize=1):
                results.append(r)
                print(r["set"], r["orbit_id"], f"{r['cpu_seconds']:.1f}s", flush=True)
    with open(out_path, "w") as f:
        for r in results:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    print("written", out_path, len(results), "orbits")


if __name__ == "__main__":
    main()
