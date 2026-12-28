"""Step 1: describe every orbit of a development family from its own trajectory (no linearised
equations here). One integration over one period per orbit.

Run:  .env/bin/python experiments/032_boundary_physics/01_orbit_table.py [roadmap_case2|roadmap_case1]
Out:  results/032_boundary_physics/orbit_table__<subset>.jsonl  (resumable), then .csv
"""
import sys

import numpy as np

import common as C

NGRID = 1024


def work(rec):
    from rfi import dynamics as dyn
    m = np.array(rec["masses"], float)
    m1, m2, m3 = m
    s0 = dyn.flatten(rec["q0"], rec["v0"])
    T, th = float(rec["period"]), float(rec["relative_rotation"])
    g = np.linspace(0.0, T, NGRID + 1)
    tr = dyn.propagate(s0, m, T, 2, grid=g)
    q = tr[:, :6].reshape(-1, 3, 2)
    v = tr[:, 6:].reshape(-1, 3, 2)
    out = {"id": rec["id"], "m1": m1, "m2": m2, "m3": m3, "T": T, "theta": th}
    E = dyn.energy(s0, m, 2)
    L = dyn.angular_momentum(s0, m, 2)[2]
    out["E"], out["L"] = E, L
    # windings and distance extremes of each pair
    for name, (i, j) in (("12", (0, 1)), ("13", (0, 2)), ("23", (1, 2))):
        d = q[:, i] - q[:, j]
        rr = np.hypot(d[:, 0], d[:, 1])
        ang = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
        out[f"wind_{name}"] = float((ang[-1] - ang[0]) / (2 * np.pi))
        out[f"rmin_{name}"], out[f"rmax_{name}"] = float(rr.min()), float(rr.max())
        out[f"nperi_{name}"] = int(np.sum((rr[1:-1] < rr[:-2]) & (rr[1:-1] <= rr[2:])))
    # hierarchical elements: inner = (2, 3), outer = 1 about the centre of mass of (2, 3)
    mu_in, M = m2 + m3, m.sum()
    r_in, v_in = q[:-1, 1] - q[:-1, 2], v[:-1, 1] - v[:-1, 2]
    cm23 = (m2 * q[:-1, 1] + m3 * q[:-1, 2]) / mu_in
    vcm23 = (m2 * v[:-1, 1] + m3 * v[:-1, 2]) / mu_in
    r_out, v_out = q[:-1, 0] - cm23, v[:-1, 0] - vcm23
    ai, ei, pi_, hi = C.kepler_elements(r_in, v_in, mu_in)
    ao, eo, po, ho = C.kepler_elements(r_out, v_out, M)
    rot = th * g[:-1] / T                      # pattern rotation
    for nm, arr in (("a_in", ai), ("e_in", ei), ("a_out", ao), ("e_out", eo)):
        out[nm + "_mean"], out[nm + "_min"], out[nm + "_max"] = float(arr.mean()), float(arr.min()), float(arr.max())
    out["h_in_sign"], out["h_out_sign"] = float(np.sign(hi.mean())), float(np.sign(ho.mean()))
    out["Rout_min"], out["Rout_max"] = float(np.hypot(*r_out.T).min()), float(np.hypot(*r_out.T).max())
    # time-averaged eccentricity vectors in the frame rotating with the pattern
    zi = np.mean(ei * np.exp(1j * (pi_ - rot)))
    zo = np.mean(eo * np.exp(1j * (po - rot)))
    out["evec_in_abs"], out["evec_in_arg"] = float(abs(zi)), float(np.angle(zi))
    out["evec_out_abs"], out["evec_out_arg"] = float(abs(zo)), float(np.angle(zo))
    # where along the period the outer body is closest to / farthest from the pair
    Ro = np.hypot(*r_out.T)
    out["t_outer_peri"], out["t_outer_apo"] = float(g[np.argmin(Ro)] / T), float(g[np.argmax(Ro)] / T)
    # reversing symmetry at T/2: in the frame rotated by theta/2 all bodies on the x axis with
    # velocities along y
    k = NGRID // 2
    c, s = np.cos(-th / 2), np.sin(-th / 2)
    R = np.array([[c, -s], [s, c]])
    qh, vh = q[k] @ R.T, v[k] @ R.T
    out["sym_half_resid"] = float(max(np.max(np.abs(qh[:, 1])), np.max(np.abs(vh[:, 0]))))
    out["order_t0"] = "".join(str(i + 1) for i in np.argsort(q[0, :, 0]))
    out["order_half"] = "".join(str(i + 1) for i in np.argsort(qh[:, 0]))
    # mean moment of inertia and potential
    cmq = q[:-1] - (m[:, None] * q[:-1]).sum(1, keepdims=True) / M
    out["I_mean"] = float(np.mean(np.sum(m[:, None] * cmq * cmq, axis=(1, 2))))
    # Hill-type quantity: L^2 |E| against its value at the Euler collinear and Lagrange
    # relative equilibria
    crit, resid = C.hill_critical(m1, m2, m3)
    out["L2E"] = L * L * abs(E)
    out["L2E_coll_mid1"], out["L2E_coll_mid2"], out["L2E_coll_mid3"] = crit
    out["L2E_lagrange"] = C.lagrange_L2E(m1, m2, m3)
    out["euler_cc_resid"] = resid
    # scale-free period
    out["tau"] = T * abs(E) ** 1.5
    # closure of this integration (state at T rotated back)
    sT = dyn.rotation_matrix(-th, 2) @ tr[-1]
    out["closure"] = float(np.max(np.abs(sT - s0)))
    return out


if __name__ == "__main__":
    import json
    import pandas as pd
    from rfi import jobs
    subset = sys.argv[1] if len(sys.argv) > 1 else "roadmap_case2"
    recs = C.load_dev(subset)
    slim = [{k: r[k] for k in ("id", "masses", "q0", "v0", "period", "relative_rotation")} for r in recs]
    outp = C.RES / f"orbit_table__{subset}.jsonl"
    print(jobs.run(work, slim, outp, workers=4, chunksize=32, log_every=5000))
    df = pd.DataFrame(jobs.read(outp)).sort_values(["m1", "m2"]).reset_index(drop=True)
    df.to_csv(C.RES / f"orbit_table__{subset}.csv", index=False)
    print(df.describe().T.to_string())
