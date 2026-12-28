"""Round 4 design, scout "rule": a second code for the round-4 radius, written from the words of
REPORT.md section 5 ("The definition in protocol-ready wording") and sharing no function with rule4.py.

DESIGN PHASE of round 4; development orbits only; no neighbour is run.

What is different from rule4.py, on purpose
    integrator      scipy's DOP853 (explicit Runge-Kutta, order 8), relative tolerance 1e-13, with the
                    variational equations written out here; rule4.py uses the heyoka Taylor method
                    at tolerance 1e-18 through the frozen module rfi.dynamics
    phase times     read from the stretched time in units of time (rule4.py: in fractions of the period)
    normal space    the projector I - pinv(A) A from a pseudo-inverse of the eight conditions,
                    which are typed in again here; rule4.py uses a QR factor
    generator       the counter and the three multiply-xor-shift steps in Python whole numbers
                    (no numpy integer type); the first values are compared with rule4.py in the report
    lines, levels   typed in again from the text
    shape points    every point of every phase is kept and reduced by a dominance filter; rule4.py
                    takes the vertices of a convex hull
The same in both: numpy's eigenvalue routine, the stored angles, signs, twist and scales of the
preparation row, and the author (one AI agent wrote both; this is NOT the independent recomputation
that the round-4 freeze needs, it is a check that the words suffice).

Run:  ../../../.env/bin/python -B second_code.py --per-set 2
Writes results/130_round4_design/rule/second_code.csv (rows named "<set>#<row>").
"""
import argparse
import math
import time

import numpy as np
from scipy.integrate import solve_ivp

G, N_FINE, N_DIR, SEED = 2048, 32768, 256, 1
PAIRS = ((0, 1), (0, 2), (1, 2))
MASK = (1 << 64) - 1


# ---------------------------------------------------------------------------- dynamics
def acc_and_tidal(q, m):
    a = np.zeros((3, 2))
    Tt = np.zeros((6, 6))
    for i, j in PAIRS:
        d = q[j] - q[i]
        r2 = d @ d
        r = math.sqrt(r2)
        a[i] += m[j] * d / (r2 * r)
        a[j] -= m[i] * d / (r2 * r)
        K = (np.eye(2) / (r2 * r) - 3.0 * np.outer(d, d) / (r2 * r2 * r))      # d(d / r^3) / d d
        for (b, c, sgn, mass) in ((i, i, -1.0, m[j]), (i, j, 1.0, m[j]), (j, j, -1.0, m[i]), (j, i, 1.0, m[i])):
            Tt[2 * b:2 * b + 2, 2 * c:2 * c + 2] += sgn * mass * K
    return a, Tt


def rhs_flow(t, y, m):
    a, _ = acc_and_tidal(y[:6].reshape(3, 2), m)
    return np.concatenate([y[6:], a.ravel()])


def rhs_var(t, y, m):
    a, Tt = acc_and_tidal(y[:6].reshape(3, 2), m)
    Phi = y[12:].reshape(12, 12)
    dPhi = np.vstack([Phi[6:], Tt @ Phi[:6]])
    return np.concatenate([y[6:12], a.ravel(), dPhi.ravel()])


def stretch(q):
    s = 0.0
    for i, j in PAIRS:
        d = q[j] - q[i]
        s += 1.0 / (d @ d)
    return s ** (-0.75)


# ---------------------------------------------------------------------------- generator
def splitmix_out(c):
    z = (c * 0x9E3779B97F4A7C15) & MASK
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK
    return z ^ (z >> 31)


_NORMALS = {}


def normal_vectors(n_dir=N_DIR, seed=SEED):
    """(G, n_dir, 12) from Python whole numbers. Slow (about a minute); made once per run."""
    key = (n_dir, seed)
    if key not in _NORMALS:
        u = np.empty((G, n_dir, 12))
        for g in range(G):
            for k in range(n_dir):
                base = (seed << 40) + (g << 24) + (k << 4) + 1
                u[g, k] = [((splitmix_out((base + a) & MASK) >> 11) + 0.5) / 9007199254740992.0 for a in range(12)]
        out = np.empty_like(u)
        rr = np.sqrt(-2.0 * np.log(u[..., 0::2]))
        out[..., 0::2] = rr * np.cos(2.0 * math.pi * u[..., 1::2])
        out[..., 1::2] = rr * np.sin(2.0 * math.pi * u[..., 1::2])
        _NORMALS[key] = out
    return _NORMALS[key]


# ---------------------------------------------------------------------------- one orbit
def conditions(x, m, ell, u):
    """The eight conditions in coordinates y = sg * d (Euclidean norm = scale-free norm)."""
    M = m.sum()
    sg = np.sqrt(np.concatenate([np.repeat(m / M, 2) / ell ** 2, np.repeat(m / M, 2) / u ** 2]))
    q, v = x[:6].reshape(3, 2), x[6:].reshape(3, 2)
    a, _ = acc_and_tidal(q, m)
    rows = []
    for c in range(2):                                           # centre of mass, mean velocity
        e = np.zeros(12)
        e[c:6:2] = m
        rows.append(e / sg)
        e = np.zeros(12)
        e[6 + c::2] = m
        rows.append(e / sg)
    rows.append(np.concatenate([(-m[:, None] * a).ravel(), (m[:, None] * v).ravel()]) / sg)        # energy
    gl = np.zeros(12)                                            # angular momentum sum m (x vy - y vx)
    for i in range(3):
        gl[2 * i], gl[2 * i + 1] = m[i] * v[i, 1], -m[i] * v[i, 0]
        gl[6 + 2 * i], gl[6 + 2 * i + 1] = -m[i] * q[i, 1], m[i] * q[i, 0]
    rows.append(gl / sg)
    rows.append(np.concatenate([v.ravel(), a.ravel()]) * sg)     # flow direction
    rot = np.zeros(12)                                           # rotation of the whole system
    for i in range(3):
        rot[2 * i], rot[2 * i + 1] = -q[i, 1], q[i, 0]
        rot[6 + 2 * i], rot[6 + 2 * i + 1] = -v[i, 1], v[i, 0]
    rows.append(rot * sg)
    return np.array(rows), sg


def level(values, weights, share=0.5):
    order = np.argsort(-values, kind="stable")
    cum = np.cumsum(weights[order])
    pos = int(np.searchsorted(cum, share * cum[-1] * (1.0 - 1e-12), side="left"))
    return float(values[order[min(pos, len(values) - 1)]])


def lines_of(omega, K, mm):
    found = {}
    for k1 in range(0, 5):
        for k2 in range(-4, 5):
            o = abs(k1) + abs(k2)
            if o == 0 or o > 4 or (k1 == 0 and k2 < 0):
                continue
            y = k1 * omega[0] + k2 * omega[1]
            r = (-(k1 * mm[0] + k2 * mm[1])) % K
            n0 = r + K * math.floor((y - r) / K)
            for n in (n0, n0 + K):
                d = n - y
                if d == 0.0:
                    continue
                gcd = math.gcd(math.gcd(k1, abs(k2)), abs(n))
                key = (k1 // gcd, k2 // gcd, n // gcd)
                if key not in found or o < found[key][3]:
                    found[key] = (k1, k2, d, o)
    return list(found.values())


def radius(rec, rtol=1e-13):
    orb, tw = rec["orb"], rec["twist"]
    m = np.asarray(orb["masses"], float)
    x0 = np.asarray(orb["state0"], float)
    T, theta, ell, u = float(orb["period"]), float(orb["relative_rotation"]), float(orb["ell"]), float(orb["u"])
    omega, sigma, tau, U = tw["omega"], tw["sigma"], np.asarray(tw["tau"], float), float(tw["action_unit"])
    scale = np.concatenate([np.full(6, ell), np.full(6, u)])
    # step 1: stretched time and phase times (in units of time)
    tf = T * np.arange(N_FINE + 1) / N_FINE
    sol = solve_ivp(rhs_flow, (0.0, T), x0, method="DOP853", t_eval=tf, rtol=rtol, atol=rtol * 1e-2 * scale, args=(m,))
    gf = np.array([stretch(y[:6].reshape(3, 2)) for y in sol.y.T])
    s = np.concatenate([[0.0], np.cumsum(0.5 * (1.0 / gf[1:] + 1.0 / gf[:-1]))]) / N_FINE
    tph = np.interp(np.arange(G) * s[-1] / G, s, tf)
    # step 2: states and flow at the phases and at T
    y0 = np.concatenate([x0, np.eye(12).ravel()])
    at = np.concatenate([np.full(12, 1.0), np.full(144, 1.0)]) * rtol * 1e-2
    at[:12] *= scale
    te = np.concatenate([tph[1:], [T]])
    sv = solve_ivp(rhs_var, (0.0, T), y0, method="DOP853", t_eval=te, rtol=rtol, atol=at, args=(m,))
    Y = np.vstack([y0[None, :], sv.y.T])
    X, Phi = Y[:G, :12], Y[:G, 12:].reshape(G, 12, 12)
    PhiT = Y[G, 12:].reshape(12, 12)
    w = np.array([stretch(x[:6].reshape(3, 2)) for x in X])
    w /= w.sum()
    # step 4: modes
    c_, s_ = math.cos(-theta), math.sin(-theta)
    Rm = np.kron(np.eye(6), np.array([[c_, -s_], [s_, c_]]))
    ev, vec = np.linalg.eig(Rm @ PhiT)
    Wm = np.diag(np.repeat(m, 2))
    J = np.block([[np.zeros((6, 6)), Wm], [-Wm, np.zeros((6, 6))]])
    taken, V = [], []
    for j in range(2):
        i = min((i_ for i_ in range(12) if i_ not in taken), key=lambda i_: abs(ev[i_] - np.exp(2j * math.pi * omega[j])))
        taken.append(i)
        v = vec[:, i]
        V.append(v / math.sqrt(2.0 * abs(v.real @ J @ v.imag)))
    # rays
    nrm = normal_vectors()
    s2 = np.empty((G, N_DIR, 2))
    pts = []
    Smat = np.zeros((3, 12))
    for g in range(G):
        A, sg = conditions(X[g], m, ell, u)
        Pn = np.eye(12) - np.linalg.pinv(A) @ A
        y = nrm[g] @ Pn
        y /= np.linalg.norm(y, axis=1)[:, None]
        for j in range(2):
            amp = y @ ((J @ (Phi[g] @ V[j])) / sg)
            s2[g, :, j] = amp.real ** 2 + amp.imag ** 2
        # shape points of this phase
        q, vv = X[g, :6].reshape(3, 2), X[g, 6:].reshape(3, 2)
        a, _ = acc_and_tidal(q, m)
        Smat[:] = 0.0
        for row, (i, jj) in enumerate(PAIRS):
            d = q[jj] - q[i]
            d = d / math.sqrt(d @ d)
            Smat[row, 2 * jj:2 * jj + 2], Smat[row, 2 * i:2 * i + 2] = d, -d
        Sm = Smat / ell
        t = Sm @ np.concatenate([vv.ravel(), a.ravel()])
        pts.append((t, [Sm @ (Phi[g] @ V[0]), Sm @ (Phi[g] @ V[1])]))
    tn = np.array([np.linalg.norm(t) for t, _ in pts])
    H = []
    al = math.pi * (np.arange(180) + 0.5) / 180
    for (t, sv2), n_ in zip(pts, tn):
        if n_ < 1e-6 * tn.max() or n_ == 0.0:
            continue
        th = t / n_
        b = np.array([1.0, 0.0, 0.0]) if abs(th[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
        e1 = np.cross(th, b)
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(th, e1)
        nv = np.cos(al)[:, None] * e1 + np.sin(al)[:, None] * e2
        H.append(np.column_stack([np.abs(nv @ sv2[0]), np.abs(nv @ sv2[1])]))
    H = np.concatenate(H)
    o = np.lexsort((-H[:, 1], -H[:, 0]))                           # dominance filter
    H = H[o]
    run = np.maximum.accumulate(H[:, 1])
    keep = np.ones(len(H), bool)
    keep[1:] = H[1:, 1] > run[:-1]
    H = H[keep]
    s2 = s2.reshape(-1, 2)
    wt = np.repeat(w, N_DIR)
    wt /= wt.sum()
    # rho_geo
    a_act = 2.0 * math.pi * s2 * np.asarray(sigma, float)[None, :] / U
    frac = {1: 0.25, 2: 0.25, 3: 0.5, 4: 1.0}
    lev = np.full(len(s2), -np.inf)
    for k1, k2, d, o_ in lines_of(omega, int(rec["K"]), rec["m"]):
        gv = (tau * U).T @ np.array([k1, k2], float) / d
        lev = np.maximum(lev, (a_act @ gv) / frac[o_])
    lam = level(lev, wt)
    rho_geo = 1.0 / math.sqrt(lam) if lam > 0 else math.inf
    # the recommended primary: no sign-definite line, one fraction 1/4
    lev_res = np.full(len(s2), -np.inf)
    for k1, k2, d, o_ in lines_of(omega, int(rec["K"]), rec["m"]):
        if k1 != 0 and k2 != 0 and sigma[0] * k1 * sigma[1] * k2 < 0:
            continue
        gv = (tau * U).T @ np.array([k1, k2], float) / d
        lev_res = np.maximum(lev_res, (a_act @ gv) / 0.25)
    lam_res = level(lev_res, wt)
    rho_res = 1.0 / math.sqrt(lam_res) if lam_res > 0 else math.inf
    amp = np.sqrt(s2)
    best = np.full(len(amp), -np.inf)
    for i in range(0, len(H), 64):
        best = np.maximum(best, (amp @ H[i:i + 64].T).max(axis=1))
    E = level(2.0 * best, wt)
    return {"rho_geo": rho_geo, "E_perp": E, "P": min(rho_geo, 1.41 / E), "rho_res": rho_res, "P_primary": min(rho_res, 1.41 / E),
            "steps_flow": int(sol.nfev), "steps_var": int(sv.nfev)}


def main():
    import pandas as pd
    import r4_data as D
    import rule4 as R
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-set", type=int, default=2)
    a = ap.parse_args()
    t0 = time.time()
    nrm = normal_vectors()
    ref = R.normals(np.arange(G), N_DIR, SEED)
    gen = {"values_compared": int(nrm.size), "largest_difference_of_a_normal_number": float(np.abs(nrm - ref).max()),
           "seconds_python_generator": time.time() - t0}
    print(gen)
    rows = []
    for s in D.R3_SETS + D.DEV_SETS:
        recs = D.round3(s) if s in D.R3_SETS else D.development(s)
        pick = np.linspace(0, len(recs) - 1, a.per_set).round().astype(int)
        for i in pick:
            rec = recs[int(i)]
            t1 = time.time()
            mine = radius(rec)
            lib = R.predict(rec["orb"], rec["twist"], rec["K"], rec["m"])
            libv = {"rho_geo": lib["rho_geo"], "E_perp": lib["E_perp"], "P": lib["P"], "rho_res": lib["primary"]["rho_res"], "P_primary": lib["primary"]["P"]}
            rows.append({"key": rec["key"], "set": s, **{k + "_second": v for k, v in mine.items()},
                         **{k + "_library": v for k, v in libv.items()},
                         **{"rel_" + k: mine[k] / libv[k] - 1.0 for k in libv}, "seconds": time.time() - t1})
            print(rows[-1]["key"], "rel rho_geo %.2e E_perp %.2e P(round-3 form) %.2e rho_res %.2e P(primary) %.2e  %.0f s" % (
                rows[-1]["rel_rho_geo"], rows[-1]["rel_E_perp"], rows[-1]["rel_P"], rows[-1]["rel_rho_res"], rows[-1]["rel_P_primary"], rows[-1]["seconds"]), flush=True)
    df = pd.DataFrame(rows)
    for k, v in gen.items():
        df[k] = v
    df.to_csv(D.OUT / "second_code.csv", index=False)
    print(df[["rel_rho_geo", "rel_E_perp", "rel_P", "rel_rho_res", "rel_P_primary"]].abs().describe())


if __name__ == "__main__":
    main()
