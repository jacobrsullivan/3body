"""Step 0. One orbit-derived quantity that the development table lacks: the smallest distance of
each pair of bodies over one period, and from it the mass-metric distance of the orbit to the
collision set, in the scale-free norm of campaign 1 (positions only):

    D_bc = sqrt( m_b m_c / ((m_b + m_c) M) ) x min_t r_bc(t) / ell,     rho_coll = min over pairs.

sqrt(m_b m_c / (m_b + m_c)) |q_b - q_c| is the smallest mass-weighted displacement of the
positions that brings bodies b and c together (move both towards their common centre of mass).
The Hamiltonian is singular only on the collision set, so rho_coll bounds from above the
distance within which any series around the orbit can converge. It is NOT the cap of campaign 1.

What is computed: each stored reference orbit (orb.state0, orb.masses, orb.period of the
preparation rows of campaign 1, read only) is integrated once over one period with scipy's
DOP853 (rtol 1e-11, atol 1e-13), 4,096 output times. No neighbour is integrated. The integrator
of campaign 1 is not imported. Check: the smallest pair distance found is compared with the
stored orb.d_min, and the state after one period with the start (up to the stored rotation).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp

import theory_lib as T

V1 = T.V2.parent / "rf-influence-v1"
PAIRS = ((0, 1), (0, 2), (1, 2))


def rhs(t, x, m):
    q = x[:6].reshape(3, 2)
    a = np.zeros((3, 2))
    for b in range(3):
        for c in range(3):
            if b != c:
                dq = q[c] - q[b]
                a[b] += m[c] * dq / (dq @ dq) ** 1.5
    return np.concatenate([x[6:], a.ravel()])


def one(orb):
    m = np.array(orb["masses"], dtype=float)
    x0 = np.array(orb["state0"], dtype=float)
    Tp = float(orb["period"])
    ts = np.linspace(0.0, Tp, 4097)
    sol = solve_ivp(rhs, (0.0, Tp), x0, method="DOP853", t_eval=ts, rtol=1e-11, atol=1e-13, args=(m,))
    q = sol.y[:6].T.reshape(-1, 3, 2)
    M = m.sum()
    out = {}
    for b, c in PAIRS:
        r = np.linalg.norm(q[:, b] - q[:, c], axis=1)
        out[f"rmin_{b+1}{c+1}"] = float(r.min())
        out[f"rmax_{b+1}{c+1}"] = float(r.max())
        out[f"D_{b+1}{c+1}"] = float(math.sqrt(m[b] * m[c] / ((m[b] + m[c]) * M)) * r.min() / orb["ell"])
    out["d_min_here"] = min(out[f"rmin_{b+1}{c+1}"] for b, c in PAIRS)
    out["d_min_stored"] = float(orb["d_min"])
    key = min(PAIRS, key=lambda p: out[f"D_{p[0]+1}{p[1]+1}"])
    out["rho_coll"] = out[f"D_{key[0]+1}{key[1]+1}"]
    out["rho_coll_pair"] = f"{key[0]+1}{key[1]+1}"
    # closure after one period, up to the stored rotation (positions, relative to ell)
    th = float(orb["relative_rotation"])
    c_, s_ = math.cos(th), math.sin(th)
    R = np.array([[c_, -s_], [s_, c_]])
    q0 = x0[:6].reshape(3, 2)
    out["closure_here"] = float(np.abs(q[-1] - q0 @ R.T).max() / orb["ell"])
    return out


def main():
    d, m = T.load_main()
    need = {}
    for r in m.itertuples():
        prep = [p for p in r.src_orbit.split(";") if p.endswith("prep.jsonl")]
        if len(prep) != 1:
            sys.exit(f"no single preparation file for {r.uid}: {r.src_orbit}")
        if "/sealed/" in prep[0]:
            sys.exit("refusing a sealed path")
        need.setdefault(prep[0], {})[r.orbit_id] = r.uid
    rows = []
    for path, ids in sorted(need.items()):
        found = 0
        with open(V1 / path) as fh:
            for line in fh:
                rec = json.loads(line)
                oid = rec.get("id")
                if oid in ids and rec.get("orb"):
                    o = one(rec["orb"])
                    o["uid"] = ids[oid]
                    rows.append(o)
                    found += 1
        print(f"{path}: {found} of {len(ids)}", flush=True)
        if found != len(ids):
            sys.exit("an orbit of the table was not found in its preparation file")
    out = pd.DataFrame(rows).set_index("uid").sort_index()
    out.to_csv(T.OUT / "orbit_geometry.csv", float_format="%.10g")
    rel = (out.d_min_here / out.d_min_stored - 1).abs()
    print("rows", len(out), "largest relative difference of d_min to the stored value", float(rel.max()),
          "largest closure", float(out.closure_here.max()))


if __name__ == "__main__":
    main()
