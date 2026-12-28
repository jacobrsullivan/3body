"""Experiment 083, part 3 (EXPLORATORY, post hoc): the linear prediction of the "departure" ratio.

For every stored neighbour of the 141 linearly stable sampled orbits of opening 1 that was alive
at 2,000 periods, the neighbour is drawn again (same seed stream, checked against the stored
phase), and its displacement is propagated with the LINEARISED flow along the reference orbit:

    d(t0 + n T + j T/16) = Phi_j B c_n,   c_n = M_red^n c_0,   c_0 = B^T G d0,

where t0 is the base-point time, Phi_j the Jacobian of the flow from the base point over j/16
of a period (rfi.dynamics variational integrator, tolerance 1e-18), B the basis of the reduced
normal space at the base point (rfi.neighbourhood.normal_basis, orthonormal in the O3 norm with
metric G), and M_red = B^T G Phi_16 B the 4 x 4 reduced monodromy matrix. Dropping the
components along the flow and the rotation is exact for the excursion to first order (they move
the point along the shape curve or not at all). The predicted point x_ref + d is then scored
with the tool's own observable (nb.shape_excursion against nb.reference_shape_curve, the same
16 samples per period): predicted first-period excursion, predicted largest excursion up to
1,000 and 2,000 periods, and their ratio. Nothing nonlinear enters the prediction, so a
neighbour whose predicted ratio exceeds 10 is "departed" by the frozen rule while moving on
the linear (quasi-periodic, bounded) solution.

Per orbit also: eigen-angles of M_red (check against the labeller's angles), and the largest
singular value of the reduced transition matrix B(tau)^T G Phi(tau) B(0) M_red^n over n <= 2,000
and 64 values of tau (the largest growth of the O3 norm that the linear flow allows from phase 0).

Output: results/083_opening1_remeasure/part3_linear.jsonl (one line per orbit). Resumable.
"""
import argparse
import json
import math
import time

import numpy as np

import remeasure_lib as rl
from remeasure_lib import nb, pl

from rfi import dynamics as dyn, jobs  # noqa: E402

N_MAX = 2000
SEEDS = {"iso": None, "isox": None}     # filled from the config in main()


def shape_of(x, ell):
    """x: (..., 12) planar states -> (..., 3) scaled pair distances."""
    q = x[..., :6].reshape(x.shape[:-1] + (3, 2))
    return nb.pair_distances(q) / ell


def var_grid(xb, masses, period, m):
    """States and Jacobians from xb at times j * period / m, j = 0..m."""
    ta = dyn.integrator(2, 1, 0, 1e-18)
    ta.time = 0.0
    ta.pars[:] = masses
    ta.state[:12] = xb
    ta.state[12:] = np.eye(12).ravel()
    arr = np.asarray(ta.propagate_grid(period * np.arange(m + 1) / m)[-1])
    return arr[:, :12].copy(), arr[:, 12:].reshape(m + 1, 12, 12).copy()


def orbit_level(orb, g):
    """Reduced monodromy at phase 0, its angles, and the largest O3-norm growth of the linear flow."""
    masses, T, ell, u = orb["masses"], orb["period"], orb["ell"], orb["u"]
    x0 = np.asarray(orb["state0"])
    m = 64
    X, Phi = var_grid(x0, masses, T, m)
    B0 = nb.normal_basis(x0, masses, 2, ell, u)
    Mred = B0.T @ (g[:, None] * (Phi[m] @ B0))
    ev = np.linalg.eigvals(Mred)
    ang = sorted(set(round(abs(math.atan2(e.imag, e.real)) / (2 * math.pi), 12) for e in ev))
    # transition matrices to tau_j in O3-orthonormal coordinates at both ends
    Tj = np.array([nb.normal_basis(X[j], masses, 2, ell, u).T @ (g[:, None] * (Phi[j] @ B0)) for j in range(m)])
    P = np.eye(4)
    smax = np.zeros(N_MAX + 1)
    smin_of_max = None
    for n in range(N_MAX + 1):
        sv = np.linalg.svd(Tj @ P, compute_uv=False)
        smax[n] = sv[:, 0].max()
        P = Mred @ P
    # the same without the within-period part (pure powers of the reduced monodromy)
    P = np.eye(4)
    spow = 0.0
    for n in range(N_MAX + 1):
        spow = max(spow, float(np.linalg.svd(P, compute_uv=False)[0]))
        P = Mred @ P
    return {"angles_Mred": ang, "eig_abs_Mred": [float(abs(e)) for e in ev],
            "sympl_det_Mred": float(np.linalg.det(Mred)),
            "amp_O3_first_period": float(smax[0]), "amp_O3_100": float(smax[:101].max()),
            "amp_O3_1000": float(smax[:1001].max()), "amp_O3_2000": float(smax.max()),
            "amp_O3_powers_2000": spow,
            "cond_Mred_eigvec": float(np.linalg.cond(np.linalg.eig(Mred)[1]))}


def work(item):
    orb, rows = item["orb"], item["rows"]
    t_cpu = time.process_time()
    out = {"id": orb["id"]}
    try:
        masses, T, ell, u = orb["masses"], orb["period"], orb["ell"], orb["u"]
        assert orb["dim"] == 2 and not orb["relative_rotation"]
        g = nb.metric_diagonal(masses, 2, ell, u)
        curve = nb.reference_shape_curve(orb)
        out["orbit"] = orbit_level(orb, g)
        res = []
        for r in rows:
            x, info = nb.sample_neighbour(orb, r["rho"], r["rho_index"], r["k"], r["base_seed"], "uniform")
            if info["phase"] != r["phase"]:
                raise RuntimeError(f"draw not reproduced for {r['id']}: phase {info['phase']} != {r['phase']}")
            xb = nb.base_point(orb, info["phase"])
            d0 = x - xb
            X, Phi = var_grid(xb, masses, T, 16)
            B = nb.normal_basis(xb, masses, 2, ell, u)
            Mred = B.T @ (g[:, None] * (Phi[16] @ B))
            c = np.empty((N_MAX, 4))
            c[0] = B.T @ (g * d0)
            for n in range(1, N_MAX):
                c[n] = Mred @ c[n - 1]
            PB = Phi[:16] @ B                                    # (16, 12, 4)
            pts = X[None, :16, :] + np.einsum("jab,nb->nja", PB, c)   # (N, 16, 12)
            exc = nb.shape_excursion(shape_of(pts, ell).reshape(-1, 3), curve).reshape(N_MAX, 16)
            per = exc.max(axis=1)
            run = np.maximum.accumulate(per)
            # the O3 norm of the reduced displacement, for the same samples
            Bj = [nb.normal_basis(X[j], masses, 2, ell, u) for j in range(16)]
            Tj = np.array([Bj[j].T @ (g[:, None] * PB[j]) for j in range(16)])    # (16, 4, 4)
            nrm = np.linalg.norm(np.einsum("jab,nb->nja", Tj, c), axis=2)      # (N, 16)
            res.append({"id": r["id"], "rho_index": r["rho_index"], "k": r["k"],
                        "lin_first": float(per[0]), "lin_exc_1000": float(run[999]), "lin_exc_2000": float(run[1999]),
                        "lin_n_of_max": int(np.argmax(per)), "lin_exc_100": float(run[99]),
                        "lin_first_initial": float(exc[0, 0]),
                        "lin_norm_first": float(nrm[0].max() / r["rho"]), "lin_norm_2000": float(nrm.max() / r["rho"]),
                        "c0_norm_over_rho": float(np.linalg.norm(c[0]) / r["rho"])})
        out["neighbours"] = res
        out["status"] = "ok"
    except Exception as exc:  # noqa: BLE001
        out["status"] = "error"
        out["error"] = repr(exc)[:400]
    out["cpu"] = time.process_time() - t_cpu
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--limit", type=int, default=0, help="first orbits only (test)")
    ap.add_argument("--out", default=str(rl.OUT / "part3_linear.jsonl"))
    a = ap.parse_args()
    assert 1 <= a.workers <= 4
    cfg = rl.cfg()
    seeds = {"iso": int(cfg["o3"]["run"]["base_seed"]), "isox": int(cfg["o3"]["extra"]["base_seed"])}
    prep = rl.prep_ok()
    stable = sorted(s["id"] for s in rl.sample() if s["verdict"] == "stable")
    if a.limit:
        stable = stable[:a.limit]
    rows = rl.stored_neighbours(stable)
    by = {}
    for r in rows:
        h = (r.get("horizons") or {}).get("2000")
        if not h or not h.get("alive"):
            continue
        tag = r["id"].split("|")[1]
        by.setdefault(r["orbit"], []).append({"id": r["id"], "rho": r["rho"], "rho_index": r["rho_index"], "k": r["k"],
                                              "base_seed": seeds[tag], "phase": r["phase"]})
    items = [{"id": oid, "orb": prep[oid]["orb"], "rows": by.get(oid, [])} for oid in stable]
    print(f"{len(items)} orbits, {sum(len(i['rows']) for i in items)} neighbours alive at 2,000 periods", flush=True)
    pl.drop_error_lines(a.out)
    info = jobs.run(work, items, a.out, workers=a.workers, log_every=10)
    print(json.dumps(info)[:300], flush=True)


if __name__ == "__main__":
    main()
