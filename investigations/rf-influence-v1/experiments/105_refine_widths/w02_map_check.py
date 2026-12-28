"""DEVELOPMENT, exploratory. Check of the half-width formula on single orbits by iterating the
truncated return map (the 3-jet P1, P2, P3 of results/104_dev_master/jets/).

For one orbit and its resonance line (k, k0) nearest along the mean ray:
  1. centre on the mean ray: actions I_c = rho_c^2 * 2 pi sigma kappa, k.(omega + tau I_c) = k0;
  2. initial conditions I = I_c + k p, resonant angle psi0 = k.phi on a grid; the normal-form
     amplitudes w are mapped to section coordinates with the quadratic normalising transformation
     (u = w + H2 ww, s = V u) and iterated with s -> P1 s + P2 ss + P3 sss;
  3. a trajectory "librates" when its unwrapped resonant angle psi_t = k.phi_t - k0 t stays within
     one turn; measured half-width = half the extent in p of the librating initial conditions;
     measured libration frequency = spectral peak of the detrended psi_t of the librating
     trajectory whose excursion of psi is nearest to a quarter turn;
  4. formula: p_max = 2 sqrt(F / |M|), nu_lib = sqrt(F |M|), F = 2 |A_k| |w_1|^|k1| |w_2|^|k2| at the
     centre, M = k.tau k.

Nothing is integrated; no neighbour is simulated. The orbits are development data (sampled
linearly stable orbits of the opened family).  Output: results/105_refine_widths/map_check.json.

Run:  .env/bin/python experiments/105_refine_widths/w02_map_check.py
"""
from __future__ import annotations

import math
import time

import numpy as np

import w_lib as W

ORBITS = [("opened", "liliao_large:nonhier135445:1.028_1.011"),
          ("opened", "liliao_large:nonhier135445:0.997_1.001"),
          ("opened", "liliao_large:nonhier135445:1.032_1.020")]
N_P, N_PSI, P_SPAN, N_LIB = 81, 8, 3.0, 8.0     # grid in p (units of p_max), in psi0; iterations = N_LIB / nu_lib


def to_s(jet, w):
    """w: (n, 4) complex normal-form coordinates (w1, conj w1, w2, conj w2) -> section coords (n, 4)."""
    u = w + np.einsum("cik,ni,nk->nc", jet["H2"], w, w)
    return (u @ jet["V"].T).real


def to_w(jet, Vi, s):
    u = s @ Vi.T
    h = np.einsum("cik,ni,nk->nc", jet["H2"], u, u)
    return u - h + 2 * np.einsum("cik,ni,nk->nc", jet["H2"], u, h)


def step(jet, s):
    return (s @ jet["P1"].T + np.einsum("cij,ni,nj->nc", jet["P2"], s, s)
            + np.einsum("cijk,ni,nj,nk->nc", jet["P3"], s, s, s))


def check(df, jets, key):
    row = df[(df["set"] == key[0]) & (df["orbit_id"] == key[1])].iloc[0]
    assert key[1] not in W.test_ids()
    jet = jets[key]
    A = W.ham_coeffs(jet)
    kap = (row.kappa_1, row.kappa_2)
    sig, tau, om = jet["sigma"], jet["tau"], jet["omega"]
    zs = [z for z in W.zones(om, sig, tau, kap, A) if math.isfinite(z["rho_c"])]
    z = min(zs, key=lambda q: q["rho_c"])
    assert z["order"] in (3, 4), z
    k, k0, n = np.array(z["k"], float), z["k0"], z["order"]
    e = 2 * math.pi * np.asarray(sig, float) * np.asarray(kap, float)
    Ic = z["rho_c"] ** 2 * e
    wabs = np.sqrt(np.abs(Ic) / (2 * math.pi))
    F = 2 * z["A"] * wabs[0] ** abs(k[0]) * wabs[1] ** abs(k[1])
    M = float(k @ tau @ k)
    pmax = 2 * math.sqrt(F / abs(M))
    nulib = math.sqrt(F * abs(M))
    n_it = int(N_LIB / nulib)
    Vi = np.linalg.inv(jet["V"])
    ps = np.linspace(-P_SPAN, P_SPAN, N_P) * pmax
    psi0 = np.arange(N_PSI) / N_PSI
    PP, QQ = np.meshgrid(ps, psi0, indexing="ij")
    I0 = Ic[None, :] + PP.reshape(-1, 1) * k[None, :]
    ok = np.all(I0 * np.asarray(sig, float)[None, :] > 0, axis=1)
    a0 = np.sqrt(np.abs(I0) / (2 * math.pi))
    jm = 0 if k[0] != 0 else 1                       # the mode that carries the initial angle
    ph = np.zeros((len(I0), 2))
    ph[:, jm] = QQ.reshape(-1) / k[jm]
    wj = a0 * np.exp(2j * math.pi * ph)
    w = np.stack([wj[:, 0], wj[:, 0].conj(), wj[:, 1], wj[:, 1].conj()], axis=1)
    s = to_s(jet, w)
    nt = len(s)
    psi_prev = QQ.reshape(-1).copy()
    psi_un = psi_prev.copy()
    pmin = np.full(nt, np.inf)
    pmaxv = np.full(nt, -np.inf)
    umin, umax = psi_un.copy(), psi_un.copy()
    stride = max(1, n_it // 16384)                   # history kept every `stride` iterations
    U_hist = np.zeros((n_it // stride + 1, nt), dtype=np.float32)
    Itot0 = None
    kk = float(k @ k)
    t0 = time.time()
    for t in range(n_it):
        wv = to_w(jet, Vi, s)
        I = 2 * math.pi * np.asarray(sig, float)[None, :] * np.abs(wv[:, [0, 2]]) ** 2
        p = (I - Ic[None, :]) @ k / kk
        phi = np.angle(wv[:, [0, 2]]) / (2 * math.pi)
        psi = (phi @ k - k0 * t) % 1.0
        dpsi = (psi - psi_prev + 0.5) % 1.0 - 0.5
        psi_un = psi_un + (dpsi if t > 0 else 0.0)
        psi_prev = psi
        umin, umax = np.minimum(umin, psi_un), np.maximum(umax, psi_un)
        pmin, pmaxv = np.minimum(pmin, p), np.maximum(pmaxv, p)
        if t % stride == 0:
            U_hist[t // stride] = psi_un
        if t == 0:
            Itot0 = np.abs(I).sum(axis=1)
        s = step(jet, s)
    Itot1 = np.abs(I).sum(axis=1)
    lib = ((umax - umin) < 1.0) & ok & np.isfinite(pmaxv)
    lib2 = lib.reshape(N_P, N_PSI)
    anyl = lib2.any(axis=1)
    out = {"set": key[0], "orbit_id": key[1], "k": [int(k[0]), int(k[1])], "k0": int(k0), "order": int(n),
           "d": z["d"], "rho_c_mean_ray": z["rho_c"], "A_k": z["A"], "A_k_spread": A[z["k"]]["spread"],
           "M": M, "F_centre": F, "p_max_formula": pmax, "p_max_over_I_c_total": pmax / float(np.abs(Ic).sum()),
           "nu_lib_formula": nulib, "iterations": n_it, "trajectories": int(nt),
           "h2_max_times_amplitude": float(row.h2_max * math.sqrt(row.kappa_exact) * z["rho_c"]),
           "rho50_v2_measured": float(row.rho50_v2_final), "rho_S2": float(row.rho_S2),
           "seconds": None}
    if anyl.any():
        plo, phi_ = ps[anyl].min(), ps[anyl].max()
        out.update(p_librating_min=float(plo), p_librating_max=float(phi_),
                   half_width_measured=float((phi_ - plo) / 2),
                   half_width_measured_over_formula=float((phi_ - plo) / 2 / pmax),
                   centre_shift_over_p_max=float((phi_ + plo) / 2 / pmax),
                   n_librating=int(lib.sum()), grid_step_over_p_max=float((ps[1] - ps[0]) / pmax),
                   p_excursion_max_over_formula=float(np.max((pmaxv - pmin)[lib]) / (2 * pmax)))
        # libration frequency: the librating trajectory whose excursion of psi is nearest to 0.25 turn
        # (amplitude 0.125 turn: the pendulum frequency is then 4 % below its small-amplitude value)
        exc = np.where(lib, umax - umin, np.inf)
        i0 = int(np.argmin(np.abs(exc - 0.25)))
        nh = n_it // stride
        x = U_hist[:nh, i0].astype(float)
        tt = np.arange(nh)
        x = x - np.polyval(np.polyfit(tt, x, 1), tt)
        sp = np.abs(np.fft.rfft(x * np.hanning(nh)))
        fr = np.fft.rfftfreq(nh, d=stride)
        j = int(np.argmax(sp[3:])) + 3
        if 1 <= j < len(sp) - 1:
            a_, b_, c_ = np.log(sp[j - 1]), np.log(sp[j]), np.log(sp[j + 1])
            dj = 0.5 * (a_ - c_) / (a_ - 2 * b_ + c_)
        else:
            dj = 0.0
        nu = (j + dj) * (fr[1] - fr[0])
        out.update(nu_lib_measured=float(nu), nu_lib_measured_over_formula=float(nu / nulib),
                   psi_excursion_of_that_trajectory=float(exc[i0]))
    else:
        out.update(half_width_measured=None, n_librating=0)
    # relative change of the total action |I_1| + |I_2| from the first to the last iterate, median over
    # the circulating trajectories: a measure of the defect of the truncated (not symplectic) map
    # (trajectories with admissible actions that do not librate)
    far = ok & ~lib & np.isfinite(Itot1)
    out["total_action_drift_circulating_trajectories"] = float(np.median(np.abs(Itot1[far] / Itot0[far] - 1))) if far.any() else None
    out["n_circulating_trajectories"] = int(far.sum())
    out["seconds"] = time.time() - t0
    # the stored neighbours of this orbit: regular share inside / outside the zone of this line
    return out, lib2, ps / pmax


def neighbours_in_zone(df, jets, key, res):
    """Label v2 of the stored neighbours of the orbit, by position relative to the zone of the line."""
    import pandas as pd
    row = df[(df["set"] == key[0]) & (df["orbit_id"] == key[1])].iloc[0]
    jet = jets[key]
    nb = pd.read_parquet(W.MASTER / "dev_neighbours.parquet",
                         columns=["set", "orbit_id", "in_share_curve", "rho", "I1_hat", "I2_hat", "regnear_v2_final"])
    g = nb[(nb["set"] == key[0]) & (nb["orbit_id"] == key[1]) & nb["in_share_curve"]]
    I = np.column_stack([g.I1_hat, g.I2_hat]) * row.U
    k = np.array(res["k"], float)
    x = I @ (jet["tau"] @ k)
    F = 2 * res["A_k"] * (np.abs(I[:, 0]) / (2 * math.pi)) ** (abs(k[0]) / 2) * (np.abs(I[:, 1]) / (2 * math.pi)) ** (abs(k[1]) / 2)
    w = 2 * np.sqrt(F * abs(res["M"]))
    ins = np.abs(res["d"] - x) <= w
    before = (~ins) & (x / res["d"] < 1)
    after = (~ins) & (x / res["d"] >= 1)
    reg = g.regnear_v2_final.to_numpy().astype(bool)
    rho = g.rho.to_numpy()
    tab = []
    for r in sorted(set(rho)):
        m = rho == r
        tab.append({"rho": float(r), "n": int(m.sum()), "regular": int(reg[m].sum()),
                    "inside_zone": int((ins & m).sum()), "inside_zone_regular": int((ins & m & reg).sum()),
                    "before_zone": int((before & m).sum()), "before_zone_regular": int((before & m & reg).sum()),
                    "beyond_zone": int((after & m).sum()), "beyond_zone_regular": int((after & m & reg).sum())})
    return tab


def main():
    df, jets = W.load()
    W.OUT.mkdir(parents=True, exist_ok=True)
    res = []
    for key in ORBITS:
        out, lib2, pgrid = check(df, jets, key)
        out["librating_by_p_and_psi0"] = ["".join("#" if v else "." for v in rowl) for rowl in lib2]
        out["p_grid_over_p_max"] = [float(pgrid[0]), float(pgrid[-1]), len(pgrid)]
        out["stored_neighbours_by_zone"] = neighbours_in_zone(df, jets, key, out)
        res.append(out)
        print({k: v for k, v in out.items() if k not in ("librating_by_p_and_psi0", "stored_neighbours_by_zone")})
        for t in out["stored_neighbours_by_zone"]:
            print("   ", t)
    W.dump(res, W.OUT / "map_check.json")


if __name__ == "__main__":
    main()
