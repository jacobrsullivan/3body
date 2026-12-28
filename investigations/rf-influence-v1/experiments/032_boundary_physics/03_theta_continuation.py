"""Step 3: continuation in the rotation angle theta at FIXED masses, starting from catalogue
orbits of roadmap_case2 near each piece of the stability boundary. For every step: scale-free
angular momentum L^2 |E|, scale-free period, and (development tier) the two stability indices
from labeller A's routine. Then the events are located independently:
  theta_fold : extremum of L^2 |E| along the family (from the orbits alone);
  theta_rho1 : rho1 = +2;   theta_rho2 : rho2 = -2   (from the monodromy matrix).

Run:  .env/bin/python experiments/032_boundary_physics/03_theta_continuation.py
Out:  results/032_boundary_physics/theta_continuation.json, fig_theta_continuation.png
"""
import json

import numpy as np

import common as C

POINTS = [  # (m1, m2, note)
    (10.0, 3.0, "next to piece A (rho1 = +2)"),
    (10.2, 1.4, "next to piece A"),
    (9.1, 6.4, "next to piece A"),
    (7.6, 10.4, "next to piece A, close to the corner"),
    (5.5, 19.6, "next to piece B (rho2 = -2)"),
    (3.5, 27.6, "next to piece B"),
    (2.5, 35.6, "next to piece B"),
    (3.0, 5.0, "interior of the unstable region"),
    (20.0, 4.0, "interior of the linearly stable region"),
]
STEP, NSTEP = 5.0e-4, 60


def zeros(x, y):
    out = []
    for k in np.where(y[:-1] * y[1:] < 0)[0]:
        out.append(float(x[k] + (x[k + 1] - x[k]) * y[k] / (y[k] - y[k + 1])))
    return out


def run_point(args):
    from rfi import labels
    m1, m2, note, u0, th0 = args
    m = [m1, m2, 1.0]
    rows = []
    uc, r, it, ok = C.correct(u0, m, th0)
    for sgn in (+1, -1):
        prev, prev2, u = None, None, uc.copy()
        for k in range(0 if sgn > 0 else 1, NSTEP + 1):
            th = th0 + sgn * k * STEP
            guess = u if prev2 is None else 2 * u - prev2          # secant predictor
            un, r, it, ok = C.correct(guess, m, th)
            if not ok:
                un, r, it, ok = C.correct(u, m, th)
            if not ok or abs(un[0] - u[0]) > 0.02:      # a jump means the corrector left the branch
                break
            prev2, u = u, un
            inv = C.invariants(u, m)
            an = labels.analyse_double(C.state_from_params(u, m), m, u[3], 2, th)
            a, b = an["coeffs"]
            disc = a * a - 4 * (b - 2)
            s = np.sqrt(abs(disc))
            rows.append({"theta": th, "x1": u[0], "v1": u[1], "v2": u[2], "T": u[3], **inv,
                         "rho1": (a + s) / 2 if disc >= 0 else a / 2, "rho2": (a - s) / 2 if disc >= 0 else a / 2,
                         "disc": disc, "closure": an["closure"], "resid": r})
    rows.sort(key=lambda d: d["theta"])
    th = np.array([d["theta"] for d in rows])
    K = np.array([d["L2E"] for d in rows])
    dK = np.gradient(np.log(K), th)
    res = {"m1": m1, "m2": m2, "note": note, "theta0": th0, "n": len(rows), "theta_min": float(th.min()),
           "theta_max": float(th.max()),
           "theta_fold": zeros(th, dK),
           "theta_rho1_eq_2": zeros(th, np.array([d["rho1"] for d in rows]) - 2.0),
           "theta_rho2_eq_m2": zeros(th, np.array([d["rho2"] for d in rows]) + 2.0),
           "min_disc": float(min(d["disc"] for d in rows)),
           "rows": rows}
    return res


if __name__ == "__main__":
    import multiprocessing as mp
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    recs = C.load_dev("roadmap_case2")
    by = {(round(r["masses"][0], 1), round(r["masses"][1], 1)): r for r in recs}
    jobs_ = []
    for m1, m2, note in POINTS:
        r = by[(m1, m2)]
        ic = r["ic_strings"]
        jobs_.append((m1, m2, note, np.array([float(ic[k]) for k in ("x1", "v1", "v2", "T")]), r["relative_rotation"]))
    with mp.get_context("spawn").Pool(4) as pool:
        out = pool.map(run_point, jobs_)
    json.dump(out, open(C.RES / "theta_continuation.json", "w"))
    fig, ax = plt.subplots(3, len(out), figsize=(4.2 * len(out), 9), sharex="col")
    for j, o in enumerate(out):
        th = np.array([d["theta"] for d in o["rows"]])
        K = np.array([d["L2E"] for d in o["rows"]])
        ax[0, j].plot(th, K / K[np.argmin(np.abs(th - o["theta0"]))] - 1, "k")
        ax[0, j].set_title(f"m1={o['m1']}, m2={o['m2']}\n{o['note']}", fontsize=9)
        ax[1, j].plot(th, np.array([d["rho1"] for d in o["rows"]]) - 2, "C0")
        ax[1, j].axhline(0, color="gray", lw=0.6)
        ax[2, j].plot(th, np.array([d["rho2"] for d in o["rows"]]), "C3")
        ax[2, j].axhline(-2, color="gray", lw=0.6)
        for a in ax[:, j]:
            a.axvline(o["theta0"], color="gray", ls=":", lw=0.8)
            for t in o["theta_fold"]:
                a.axvline(t, color="C2", ls="--", lw=0.8)
        ax[2, j].set_xlabel("rotation angle theta (rad)")
    ax[0, 0].set_ylabel("L^2|E| / value at theta0 - 1")
    ax[1, 0].set_ylabel("rho1 - 2")
    ax[2, 0].set_ylabel("rho2")
    fig.suptitle("Continuation in theta at fixed masses. Dotted: catalogue theta. Dashed green: extremum of L^2|E|.", fontsize=10)
    fig.tight_layout()
    fig.savefig(C.EXP / "fig_theta_continuation.png", dpi=90)
    for o in out:
        print(f"m1={o['m1']:5.1f} m2={o['m2']:5.1f} n={o['n']:3d} theta in [{o['theta_min']:+.4f},{o['theta_max']:+.4f}]"
              f" fold {np.round(o['theta_fold'], 5)} rho1=2 {np.round(o['theta_rho1_eq_2'], 5)}"
              f" rho2=-2 {np.round(o['theta_rho2_eq_m2'], 5)} min disc {o['min_disc']:.3f}  ({o['note']})")
