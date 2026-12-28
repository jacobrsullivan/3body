"""Campaign 2, phase 0, experiment 004 (symbolic search): geometric quantities of the stored orbits.

DEVELOPMENT work. Reads the stored repeating orbits of campaign 1 (read-only: the `orb` block of the
preparation files named in column `src_orbit` of the development table), integrates each over ONE
period (the reference orbit only; no neighbour is integrated and nothing about regularity is
measured), and writes dimensionless shape quantities to
results/004_symbolic_search/orbit_features.csv.

Integrator: scipy DOP853, rtol 1e-11, atol 1e-13, 4,096 equal time samples per period. It does not
use campaign 1's library, so it writes nothing under campaign 1's folder.

Run (about 2 minutes on 2 processes):
  env -u RFI_UNSEAL_LOCKBOX PYTHONDONTWRITEBYTECODE=1 <V1>/.env/bin/python -B orbit_features.py
"""
import json
import os
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.abspath(os.path.join(HERE, "..", ".."))
V1 = os.path.abspath(os.path.join(V2, "..", "rf-influence-v1"))
OUT = os.path.join(V2, "results", "004_symbolic_search")
NS = 4096


def rhs(t, y, m):
    q = y[:6].reshape(3, 2)
    a = np.zeros((3, 2))
    for i in range(3):
        for j in range(3):
            if i != j:
                d = q[j] - q[i]
                a[i] += m[j] * d / (d @ d) ** 1.5
    return np.concatenate([y[6:], a.ravel()])


np.seterr(divide="ignore")


def one(job):
    uid, masses, state0, period, theta = job
    m = np.array(masses, float)
    y0 = np.array(state0, float)
    M = m.sum()
    # centre of mass at rest at the origin
    q0 = y0[:6].reshape(3, 2) - (m[:, None] * y0[:6].reshape(3, 2)).sum(0) / M
    v0 = y0[6:].reshape(3, 2) - (m[:, None] * y0[6:].reshape(3, 2)).sum(0) / M
    y0 = np.concatenate([q0.ravel(), v0.ravel()])
    t = np.linspace(0.0, period, NS + 1)
    sol = solve_ivp(rhs, (0.0, period), y0, method="DOP853", t_eval=t, rtol=1e-11, atol=1e-13, args=(m,))
    if not sol.success:
        return {"uid": uid, "status": "integration failed"}
    Y = sol.y.T
    q = Y[:, :6].reshape(-1, 3, 2)
    v = Y[:, 6:].reshape(-1, 3, 2)
    # closure up to the stored rotation (a check of the integration, in units of the orbit's size)
    c, s = np.cos(theta), np.sin(theta)
    R = np.array([[c, -s], [s, c]])
    qT = q[0] @ R.T
    pairs = [(0, 1), (0, 2), (1, 2)]
    r = np.stack([np.linalg.norm(q[:, i] - q[:, j], axis=1) for i, j in pairs], axis=1)[:-1]
    qq, vv = q[:-1], v[:-1]
    I = (m[None, :] * (qq ** 2).sum(2)).sum(1) / M
    ell = np.sqrt(I.mean())
    closure = float(np.abs(q[-1] - qT).max() / ell)
    rmaxpair = r.max(1)
    dmin = float(r.min())
    kmin = int(np.unravel_index(r.argmin(), r.shape)[1])
    # share of the potential energy held by the tightest pair, time mean
    w = np.stack([m[i] * m[j] / r[:, k] for k, (i, j) in enumerate(pairs)], axis=1)
    u_frac = float((w.max(1) / w.sum(1)).mean())
    # Hill ratios: separation of a pair over the Hill scale of that pair about the third body
    hill = {}  # the ratio is infinite at an instant when the third body sits at the centre of mass of the pair; only minima are kept
    for k, (i, j) in enumerate(pairs):
        h = 3 - i - j
        com = (m[i] * qq[:, i] + m[j] * qq[:, j]) / (m[i] + m[j])
        D = np.linalg.norm(qq[:, h] - com, axis=1)
        hill[k] = r[:, k] / (D * ((m[i] + m[j]) / (3.0 * m[h])) ** (1.0 / 3.0))
    order = np.argsort(m, kind="stable")  # two lightest bodies (ties: lower index first)
    a, b = sorted(order[:2])
    klight = pairs.index((a, b))
    T2 = 0.5 * (m[None, :] * (vv ** 2).sum(2)).sum(1)
    return {
        "uid": uid, "status": "ok", "closure_over_ell": closure, "ell_c": float(ell), "d_min_c": dmin,
        "dmin_over_ell": dmin / float(ell),
        "dmin_over_meanmax": dmin / float(rmaxpair.mean()),
        "inertia_ratio": float(I.max() / I.min()),
        "closepair_ratio": float(r[:, kmin].max() / r[:, kmin].min()),
        "widepair_ratio": float(rmaxpair.max() / rmaxpair.min()),
        "u_frac_tightest": u_frac,
        "hill_light_min": float(hill[klight].min()),
        "hill_any_min": float(min(hill[k].min() for k in hill)),
        "kinetic_ratio": float(T2.max() / T2.min()),
        "light_pair_is_closest": int(klight == kmin),
    }


def main():
    d = pd.read_csv(os.path.join(V2, "data", "dev_table", "dev_orbits.csv"), low_memory=False)
    d = d[d.role.isin(["in_scope", "hierarchical_in_scope"])]
    jobs, cache = [], {}
    for uid, oid, src in zip(d.uid, d.orbit_id, d.src_orbit):
        f = src.split(";")[0]
        if f not in cache:
            recs = {}
            with open(os.path.join(V1, f)) as fh:
                for line in fh:
                    r = json.loads(line)
                    if r.get("orb"):
                        recs[r["id"]] = r["orb"]
            cache[f] = recs
        o = cache[f].get(oid)
        if o is None:
            print("no stored orbit for", uid, file=sys.stderr)
            continue
        jobs.append((uid, o["masses"], o["state0"], o["period"], o.get("relative_rotation", 0.0)))
    with Pool(2) as p:
        rows = p.map(one, jobs, chunksize=8)
    out = pd.DataFrame(rows).sort_values("uid")
    os.makedirs(OUT, exist_ok=True)
    out.to_csv(os.path.join(OUT, "orbit_features.csv"), index=False, float_format="%.12g")
    print(len(out), "orbits;", (out.status != "ok").sum(), "failed; largest closure / ell:", out.closure_over_ell.max())


if __name__ == "__main__":
    main()
