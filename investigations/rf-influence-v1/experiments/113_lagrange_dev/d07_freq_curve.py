"""Experiment 113, step 7: how the libration rhythm changes with amplitude, measured directly, and
where the libration ends. A test of the first-order twist that every candidate radius uses.

DEVELOPMENT PHASE. For every linearly stable development orbit, motions are started at phase 0
from x0 + 2 Re(alpha v_j), a displacement along ONE mode of the linearised motion (v_j the mode
vector of stability angle omega_j, |alpha| the first-order amplitude |z_j|), moved onto the exact
energy and angular-momentum level of the orbit. For mode 2 (the libration of the two smaller
bodies about the triangular configuration, the "tadpole" motion) and for mode 1, a ladder of 28
amplitudes is run for 1,000 periods each (two mode phases, 0 and a quarter turn).

Measured per run: whether it reached 1,000 periods without the two smaller bodies passing within
0.01 of the triangle side and without theta leaving (0, 360); the range of theta (angle at the
largest body between the two smaller ones, 60 degrees on the orbit); the frequency nu of the
leading line of theta(t) in the two halves of the run, overall and inside the window
[0.2, 1.4] x omega_j (Hann-windowed refined Fourier search of rfi.neighbourhood.refine_frequency),
in turns per period.
Predicted from the orbit alone: the first-order amplitude of theta (2 |alpha| h_theta) and the
first-order rhythm omega_j + tau_jj I_j with I_j = 2 pi sigma_j |alpha|^2 (raw twist matrix).

Run from the campaign folder (resumable; about 2 minutes on 3 workers):
    nice -n 5 .env/bin/python -B experiments/113_lagrange_dev/d07_freq_curve.py --workers 3
Writes results/113_lagrange_dev/dev_freq_curve.jsonl.
"""
from __future__ import annotations

import argparse
import math
import sys
import time

import d_lib as D
from d_lib import np

sys.path.insert(0, str(D.ROOT / "experiments" / "104_dev_master"))

SAMPLES = 16
N_PERIODS = 1000
#: first-order theta amplitudes of the ladder, in degrees (mode 2); mode 1 uses the same |alpha|
THETA_LADDER = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 18, 20, 22, 24, 27, 30, 33, 36, 40, 45, 50, 60, 75]


def work(jb):
    import d_linear as DL
    from rfi import dynamics as dyn
    from rfi import neighbourhood as nb
    t0 = time.process_time()
    orb, tw = jb["orb"], jb["twist"]
    D.guard_not_reserved(orb["id"])
    masses = np.asarray(orb["masses"], dtype=float)
    x0 = np.asarray(orb["state0"], dtype=float)
    fr = DL.frame(orb, tw["omega"])
    tau = np.asarray(tw["tau"], dtype=float)
    sg = [int(s) for s in tw["sigma"]]
    h_theta = np.abs(fr["t_theta"])                       # (phases, 2): |f_theta Phi v_j|
    h2 = float(h_theta[:, 1].max())
    target = nb.conserved(x0, masses, 2)
    out = []
    for mode in (1, 0):
        for psi in (0.0, 0.5 * math.pi):
            for deg in THETA_LADDER:
                amp = math.radians(deg) / (2.0 * h2)      # |alpha| that gives this first-order theta amplitude in mode 2
                d = 2.0 * np.real(amp * np.exp(1j * psi) * fr["modes"][mode])
                x, res = nb.project_to_level(x0 + d, target, masses, 2, orb["ell"], orb["u"])
                rho = nb.norm(x - x0, nb.metric_diagonal(masses, 2, orb["ell"], orb["u"]))
                grid = orb["period"] * np.arange(N_PERIODS * SAMPLES + 1) / SAMPLES
                ta = dyn.integrator(2, 0, 0, 1e-18)
                ta.time = 0.0
                ta.pars[:] = masses
                ta.state[:] = x
                # stop when the two smaller bodies come within 0.01 of the triangle side: integrate in blocks
                blocks, alive, t_stop = [], True, float(N_PERIODS)
                for b in range(0, N_PERIODS, 50):
                    g = grid[b * SAMPLES:(b + 50) * SAMPLES + 1]
                    arr = np.asarray(ta.propagate_grid(g)[-1])
                    short = len(arr) < len(g)             # the integrator stopped (a collision): the run ends here
                    arr = arr[np.all(np.isfinite(arr), axis=1)] if len(arr) else arr.reshape(0, 12)
                    if len(arr) == 0:
                        alive, t_stop = False, float(b)
                        break
                    q = arr[:, :6].reshape(-1, 3, 2)
                    r23 = np.linalg.norm(q[:, 2] - q[:, 1], axis=1)
                    r1 = np.linalg.norm(q[:, 1] - q[:, 0], axis=1)
                    r2 = np.linalg.norm(q[:, 2] - q[:, 0], axis=1)
                    bad = np.nonzero((r23 < 0.02) | (r1 > 20.0) | (r2 > 20.0) | (r1 < 0.02) | (r2 < 0.02))[0]
                    if len(bad):
                        blocks.append(arr[:bad[0]])
                        alive, t_stop = False, b + bad[0] / SAMPLES
                        break
                    if short:
                        blocks.append(arr)
                        alive, t_stop = False, b + len(arr) / SAMPLES
                        break
                    blocks.append(arr[:-1])
                arr = np.concatenate(blocks) if blocks else np.zeros((0, 12))
                row = {"orbit": orb["id"], "mode": mode + 1, "psi": psi, "theta_lin_deg_mode2_scale": deg, "alpha_abs": amp,
                       "rho": rho, "level_residual": res, "alive": alive, "t_stop": t_stop,
                       "theta_lin_deg": float(math.degrees(2.0 * amp * h_theta[:, mode].max())),
                       "I_raw": 2.0 * math.pi * sg[mode] * amp ** 2,
                       "nu_first_order": tw["omega"][mode] + tau[mode, mode] * 2.0 * math.pi * sg[mode] * amp ** 2,
                       "nu_other_first_order": tw["omega"][1 - mode] + tau[1 - mode, mode] * 2.0 * math.pi * sg[mode] * amp ** 2,
                       "omega": tw["omega"]}
                if len(arr) >= 64 * SAMPLES:
                    q = arr[:, :6].reshape(-1, 3, 2)
                    ra, rb = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]
                    th = np.degrees(np.unwrap(np.arctan2(rb[:, 1], rb[:, 0]) - np.arctan2(ra[:, 1], ra[:, 0])))
                    th = th - 360.0 * round((th[0] - 60.0) / 360.0)
                    row.update({"theta_min": float(th.min()), "theta_max": float(th.max()),
                                "r23_min": float(np.linalg.norm(q[:, 2] - q[:, 1], axis=1).min())})
                    n = len(th) // 2
                    nus, nuw = [], []
                    om_j = tw["omega"][mode]
                    for seg in (th[:n], th[n:2 * n]):
                        y = seg - seg.mean()
                        f_all = nb.refine_frequency(y)
                        f_win = nb.refine_frequency(y, f0=om_j * 0.8 / SAMPLES, half_width=om_j * 0.6 / SAMPLES)
                        nus.append(float(f_all[0]) * SAMPLES)
                        nuw.append(float(f_win[0]) * SAMPLES if f_win[2] else None)
                    row["nu_theta_first_half"], row["nu_theta_second_half"] = nus
                    # the leading line inside [0.2, 1.4] x omega_j (the libration line of the mode)
                    row["nu_mode_first_half"], row["nu_mode_second_half"] = nuw
                out.append(row)
    return {"id": orb["id"], "rows": out, "cpu": time.process_time() - t0, "h_theta_mode1": float(h_theta[:, 0].max()),
            "h_theta_mode2": h2}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    w = D.workers(a.workers)
    print(D.BANNER, flush=True)
    todo = [{"id": oid, "orb": p["orb"], "twist": {k: p["twist"][k] for k in ("omega", "sigma", "tau", "action_unit")}}
            for oid, p in D.all_prep().items() if D.is_stable(p)]
    t0 = time.time()
    info = D.jobs.run(work, todo, D.OUT / "dev_freq_curve.jsonl", workers=w, log_every=10)
    print("ran %d, skipped %d, failed %d, %.0f s" % (info["ran"], info["skipped"], len(info["failed_ids"]), time.time() - t0))


if __name__ == "__main__":
    main()
