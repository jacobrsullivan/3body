"""DEVELOPMENT PHASE. Red-team check (label redteam-code, 26 December 2026): rho_geo, rho_S2,
E_perp and P of development orbits recomputed with code written from the text of
PROTOCOL_ROUND3.md (sections 2, 3.2, 3.3, 3.4, 3.6) alone. Nothing here is a test result and no
orbit of a test set is touched: the orbits are rows of the rehearsal on development orbits
(results/110_round3_test/rehearsal_dev_v2/<set>/prep.jsonl).

What is taken from the stored row and NOT recomputed: the starting state, masses, period,
relative rotation; the stability angles omega, the Krein signs sigma, the twist matrix tau and the
action unit (they come from the frozen function rfi.normal_form.analyse, which the protocol
describes but which cannot be rewritten in an afternoon).

What is recomputed with no line of the pipeline: the orbit and its linearised flow (scipy
DOP853, rtol = atol = 1e-13, not heyoka), ell and u, the stretched time, the weights, the mode
vectors, the reduced normal space, the mode projections c_j, kappa_exact, K and m, the lines, the
rays, rho_geo, rho_S2, the shape points, E_perp, P.

Two readings of the reduced normal space are run:
  "own"     an orthonormal basis of the space built here (null space by QR of the constraints);
  "frozen"  the basis of rfi.neighbourhood.normal_basis (the protocol says "the code defines
            which basis is taken").
Two readings of step 3 of section 3.4 ("at every other phase") are run: every phase that is not a
turning point, and every second phase.

Usage (from the campaign folder; about 14 s, one process):
    .env/bin/python -B notes/14_support_code/rc01_independent_recompute.py <out.json>
"""
import json
import math
import pathlib
import sys

import numpy as np
from scipy.integrate import solve_ivp

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.dont_write_bytecode = True
REH = ROOT / "results/110_round3_test/rehearsal_dev_v2"
PAIRS = ((0, 1), (0, 2), (1, 2))


# ------------------------------------------------------------------ dynamics (own code)
def rhs(x, m):
    q, v = x[:6].reshape(3, 2), x[6:].reshape(3, 2)
    a = np.zeros((3, 2))
    for i, j in PAIRS:
        d = q[j] - q[i]
        r3 = (d @ d) ** 1.5
        a[i] += m[j] * d / r3
        a[j] -= m[i] * d / r3
    return np.concatenate([v.ravel(), a.ravel()])


def jac(x, m):
    q = x[:6].reshape(3, 2)
    A = np.zeros((12, 12))
    A[:6, 6:] = np.eye(6)
    for i, j in PAIRS:
        d = q[j] - q[i]
        r2 = d @ d
        r = math.sqrt(r2)
        T = np.eye(2) / r ** 3 - 3.0 * np.outer(d, d) / r ** 5     # d(d / r^3) / dd
        # acc_i += m_j d / r^3 ; acc_j -= m_i d / r^3 ; d = q_j - q_i
        A[6 + 2 * i:8 + 2 * i, 2 * j:2 * j + 2] += m[j] * T
        A[6 + 2 * i:8 + 2 * i, 2 * i:2 * i + 2] -= m[j] * T
        A[6 + 2 * j:8 + 2 * j, 2 * j:2 * j + 2] -= m[i] * T
        A[6 + 2 * j:8 + 2 * j, 2 * i:2 * i + 2] += m[i] * T
    return A


def flow(x0, m, times, with_phi=True):
    """States (and linearised flow) at the given increasing times, from t = 0."""
    def f(t, y):
        x = y[:12]
        if not with_phi:
            return rhs(x, m)
        P = y[12:].reshape(12, 12)
        return np.concatenate([rhs(x, m), (jac(x, m) @ P).ravel()])
    y0 = np.concatenate([x0, np.eye(12).ravel()]) if with_phi else np.array(x0, float)
    times = np.asarray(times, float)
    sol = solve_ivp(f, (0.0, float(times[-1])), y0, method="DOP853", t_eval=times, rtol=1e-13, atol=1e-13)
    assert sol.success, sol.message
    Y = sol.y.T
    return (Y[:, :12], Y[:, 12:].reshape(-1, 12, 12)) if with_phi else Y


def rot12(angle):
    c, s = math.cos(angle), math.sin(angle)
    R = np.array([[c, -s], [s, c]])
    return np.kron(np.eye(6), R)


def stretch_g(X):
    q = X[..., :6].reshape(X.shape[:-1] + (3, 2))
    s = sum(1.0 / np.sum((q[..., j, :] - q[..., i, :]) ** 2, axis=-1) for i, j in PAIRS)
    return s ** (-0.75)


# ------------------------------------------------------------------ reduced normal space (own code)
def own_normal_basis(x, m, ell, u):
    """12 x 4, orthonormal in the scale-free norm: displacements that keep the centre of mass, the
    mean velocity, the energy and the angular momentum to lowest order and are orthogonal (in
    that norm) to the flow direction and to the direction of a rotation of the whole system."""
    M = m.sum()
    q, v = x[:6].reshape(3, 2), x[6:].reshape(3, 2)
    g = np.concatenate([np.repeat(m / M, 2) / ell ** 2, np.repeat(m / M, 2) / u ** 2])
    rows = []
    for ax in range(2):                                   # centre of mass, mean velocity
        r = np.zeros(12); r[ax:6:2] = m; rows.append(r)
        r = np.zeros(12); r[6 + ax::2] = m; rows.append(r)
    acc = rhs(x, m)[6:].reshape(3, 2)
    rows.append(np.concatenate([(-m[:, None] * acc).ravel(), (m[:, None] * v).ravel()]))        # grad E
    gl = np.zeros(12)                                      # grad L, L = sum m (x vy - y vx)
    for i in range(3):
        gl[2 * i], gl[2 * i + 1] = m[i] * v[i, 1], -m[i] * v[i, 0]
        gl[6 + 2 * i], gl[6 + 2 * i + 1] = -m[i] * q[i, 1], m[i] * q[i, 0]
    rows.append(gl)
    fdir = rhs(x, m)
    rdir = np.concatenate([np.column_stack([-q[:, 1], q[:, 0]]).ravel(), np.column_stack([-v[:, 1], v[:, 0]]).ravel()])
    rows.append(g * fdir)
    rows.append(g * rdir)
    A = np.array(rows) / np.sqrt(g)[None, :]              # constraints on y = sqrt(G) d
    Q, _ = np.linalg.qr(A.T, mode="complete")
    N = Q[:, 8:]                                           # orthonormal basis of the null space of A
    assert np.abs(A @ N).max() < 1e-9 * np.abs(A).max()
    return N / np.sqrt(g)[:, None]


# ------------------------------------------------------------------ the candidates (own code)
def vectors20():
    out = []
    for k1 in range(0, 5):
        for k2 in range(-4, 5):
            o = abs(k1) + abs(k2)
            if o == 0 or o > 4:
                continue
            lead = k1 if k1 != 0 else k2
            if lead > 0:
                out.append((k1, k2))
    assert len(out) == 20
    return out


def half_weight(values, weights):
    """The value that rays of weight 1/2 reach or exceed (section 3.3, step 4)."""
    order = np.argsort(-values, kind="stable")
    cum = np.cumsum(weights[order])
    target = 0.5 * (1.0 - 1e-12) * cum[-1]
    pos = int(np.argmax(cum >= target))
    return float(values[order[pos]])


def rho_geo_own(omega, sigma, tau, Au, c, w, K, mm, f=(0.25, 0.25, 0.5, 1.0)):
    lines = {}
    for k1, k2 in vectors20():
        order = abs(k1) + abs(k2)
        y = k1 * omega[0] + k2 * omega[1]
        # admitted n: n + k1 m1 + k2 m2 a multiple of K; largest admitted n <= y
        n = math.floor(y)
        while (n + k1 * mm[0] + k2 * mm[1]) % K != 0:
            n -= 1
        for nn in (n, n + K):
            d = nn - y
            if d == 0:
                continue
            g = math.gcd(math.gcd(abs(k1), abs(k2)), abs(nn))
            key = (k1 // g, k2 // g, nn // g)
            if key not in lines or order < lines[key][0]:
                lines[key] = (order, (np.asarray(tau) * Au).T @ np.array([k1, k2], float) / d)
    xi = np.random.default_rng([20261228, 1]).standard_normal((128, 4))
    xi /= np.linalg.norm(xi, axis=1)[:, None]
    cc, ww = c[::2], w[::2]
    a = np.empty((len(cc), 128, 2))
    for j in range(2):
        a[:, :, j] = 2.0 * math.pi * sigma[j] * np.abs(cc[:, j, :] @ xi.T) ** 2 / Au
    a = a.reshape(-1, 2)
    wt = np.repeat(ww, 128)
    wt = wt / wt.sum()
    level = np.full(len(a), -np.inf)
    for order, g in lines.values():
        level = np.maximum(level, (a @ g) / f[order - 1])
    lam = half_weight(level, wt)
    return (lam ** -0.5 if lam > 0 else math.inf), len(lines)


def rho_S2_own(omega, sigma, tau, Au, kappa):
    best = math.inf
    for k1, k2 in vectors20():
        y = k1 * omega[0] + k2 * omega[1]
        k0 = round(y)                                     # Python rounds an exact half to the even number
        d = k0 - y
        for j in range(2):
            a = tau[0][j] * k1 + tau[1][j] * k2
            if a != 0 and (d / a) * sigma[j] >= 0:
                best = min(best, abs(d / a))
    S2 = best / Au
    return math.sqrt(S2 * Au / (2.0 * math.pi * kappa))


def upper_hull(points):
    p = np.unique(points, axis=0)
    hull = []
    for x, y in p:
        while len(hull) >= 2 and ((hull[-1][0] - hull[-2][0]) * (y - hull[-2][1]) - (hull[-1][1] - hull[-2][1]) * (x - hull[-2][0])) >= 0:
            hull.pop()
        hull.append((x, y))
    return np.array(hull)


def e_perp_own(X, Phi, V, m, ell, c, w, phase_step_points):
    """Section 3.4. phase_step_points = 1: every phase that is not a turning point; 2: every second."""
    def S_of(x):
        q = x[:6].reshape(3, 2)
        S = np.zeros((3, 12))
        for r, (i, j) in enumerate(PAIRS):
            d = q[j] - q[i]
            d = d / np.linalg.norm(d)
            S[r, 2 * j:2 * j + 2], S[r, 2 * i:2 * i + 2] = d, -d
        return S / ell
    G = len(X)
    tang = np.array([S_of(X[g]) @ rhs(X[g], m) for g in range(G)])
    tn = np.linalg.norm(tang, axis=1)
    turning = tn < 1e-6 * tn.max()
    alpha = math.pi * (np.arange(180) + 0.5) / 180.0
    pts = []
    for g in range(0, G, phase_step_points):
        if turning[g]:
            continue
        t = tang[g]
        b = np.array([0.0, 1.0, 0.0]) if abs(t[0]) >= 0.9 * tn[g] else np.array([1.0, 0.0, 0.0])
        e1 = np.cross(t, b); e1 /= np.linalg.norm(e1)
        e2 = np.cross(t / tn[g], e1)
        nk = np.cos(alpha)[:, None] * e1[None, :] + np.sin(alpha)[:, None] * e2[None, :]
        SV = S_of(X[g]) @ Phi[g] @ V.T                     # (3, 2) complex
        pts.append(np.abs(nk @ SV))
    hull = upper_hull(np.concatenate(pts))
    xi = np.random.default_rng([20261228, 1]).standard_normal((128, 4))
    xi /= np.linalg.norm(xi, axis=1)[:, None]
    cc, ww = c[::2], w[::2]
    amp = np.stack([np.abs(cc[:, j, :] @ xi.T) for j in range(2)], axis=2).reshape(-1, 2)
    wt = np.repeat(ww, 128); wt = wt / wt.sum()
    A = 2.0 * (amp @ hull.T).max(axis=1)
    return half_weight(A, wt), int(turning.sum())


def K_and_m_own(x0, m, T, theta, ell, u, omega, V):
    """Section 3.2, calculation A, written from its sentence; and a cross-check that does not use
    a state comparison for m: (lambda')^K must equal exp(2 pi i omega_j) for the eigenvalue
    lambda' of the map of T / K whose eigenvector is the record's mode vector."""
    scale = np.concatenate([np.full(6, ell), np.full(6, u)])
    best = (1, (0, 0), None)
    mism = {}
    for K in range(2, 7):
        Xk, Pk = flow(x0, m, [0.0, T / K])
        xk, pk = Xk[-1], Pk[-1]
        z0 = (x0 / scale).reshape(6, 2) @ np.array([1.0, 1j])
        zk = (xk / scale).reshape(6, 2) @ np.array([1.0, 1j])
        a = float(np.angle(np.vdot(z0, zk)))
        mis = float(np.abs((rot12(-a) @ xk - x0) / scale).max())
        mism[K] = mis
        if mis < 1e-4:
            MK = rot12(-a) @ pk
            mm, chk = [], []
            for j in range(2):
                v = V[j]
                lam = (np.conj(v) @ MK @ v) / (np.conj(v) @ v)
                wp = (np.angle(lam) / (2 * math.pi)) % 1.0
                mm.append(int(round(K * wp - omega[j])))
                chk.append(abs(lam ** K - np.exp(2j * math.pi * omega[j])))
            best = (K, tuple(mm), max(chk))
    return best, mism


def one_orbit(row, want):
    orb, tw = row["orb"], row["twist"]
    m = np.array(orb["masses"], float)
    x0 = np.array(orb["state0"], float)
    T, theta = float(orb["period"]), float(orb["relative_rotation"])
    omega, sigma = [float(v) for v in tw["omega"]], [int(s) for s in tw["sigma"]]
    tau, Au = np.array(tw["tau"], float), float(tw["action_unit"])
    out = {"omega": omega, "sigma": sigma}
    # ell, u (section 2)
    fine = flow(x0, m, T * np.arange(32768 + 1) / 32768, with_phi=False)
    q, v = fine[:-1, :6].reshape(-1, 3, 2), fine[:-1, 6:].reshape(-1, 3, 2)
    ell = math.sqrt(np.mean(np.sum(m[None, :, None] * q ** 2, axis=(1, 2))) / m.sum())
    u = math.sqrt(np.mean(np.sum(m[None, :, None] * v ** 2, axis=(1, 2))) / m.sum())
    out["ell_own"], out["ell_stored"], out["u_own"], out["u_stored"] = ell, orb["ell"], u, orb["u"]
    # stretched time: ds = dt / g on the fine grid (trapezoid rule, my choice: the text names none)
    gf = stretch_g(fine)
    s = np.concatenate([[0.0], np.cumsum(0.5 * (1.0 / gf[1:] + 1.0 / gf[:-1]))])
    tfine = T * np.arange(32768 + 1) / 32768
    tg = np.interp(np.arange(2048) * s[-1] / 2048, s, tfine)      # linear interpolation, my choice
    times = np.concatenate([tg, [T]])
    X, Phi = flow(x0, m, times)
    Xg, Pg = X[:2048], Phi[:2048]
    w = stretch_g(Xg); w = w / w.sum()
    # mode vectors
    W = np.diag(np.repeat(m, 2))
    J = np.block([[np.zeros((6, 6)), W], [-W, np.zeros((6, 6))]])
    Mmat = rot12(-theta) @ Phi[2048]
    ev, vec = np.linalg.eig(Mmat)
    free, V = list(range(12)), []
    miss = 0.0
    for j in range(2):
        i = min(free, key=lambda n: abs(ev[n] - np.exp(2j * math.pi * omega[j])))
        free.remove(i)
        miss = max(miss, abs(ev[i] - np.exp(2j * math.pi * omega[j])))
        vj = vec[:, i]
        om = float(vj.real @ J @ vj.imag)
        V.append(vj / math.sqrt(2.0 * abs(om)))
    V = np.array(V)
    out["eigenvalue_miss"] = float(miss)
    (K, mm, powchk), mism = K_and_m_own(x0, m, T, theta, ell, u, omega, V)
    out["K_own"], out["m_own"], out["K_power_check"], out["mismatch_by_K"] = K, list(mm), powchk, mism
    for basis in ("own", "frozen"):
        if basis == "frozen":
            sys.path.insert(0, str(ROOT / "src"))
            from rfi import neighbourhood as nb
            B = [nb.normal_basis(Xg[g], m, 2, orb["ell"], orb["u"]) for g in range(2048)]
        else:
            B = [own_normal_basis(Xg[g], m, ell, u) for g in range(2048)]
        c = np.empty((2048, 2, 4), complex)
        for g in range(2048):
            JP = J @ Pg[g]
            for j in range(2):
                c[g, j] = B[g].T @ (JP @ V[j])
        kappa = float(np.sum(w * ((np.abs(c[:, 0]) ** 2).sum(axis=1) + (np.abs(c[:, 1]) ** 2).sum(axis=1)) / 4.0))
        rg, n_lines = rho_geo_own(omega, sigma, tau, Au, c, w, K, mm)
        rg_k1, _ = rho_geo_own(omega, sigma, tau, Au, c, w, 1, (0, 0))
        rs2 = rho_S2_own(omega, sigma, tau, Au, kappa)
        e_all, n_turn = e_perp_own(Xg, Pg, V, m, ell, c, w, 1)
        e_2nd, _ = e_perp_own(Xg, Pg, V, m, ell, c, w, 2)
        out[basis] = {"kappa_exact": kappa, "rho_geo": rg, "rho_geo_K1": rg_k1, "n_lines": n_lines, "rho_S2": rs2,
                      "E_perp_every_phase": e_all, "E_perp_every_second_phase": e_2nd, "turning_points": n_turn,
                      "P_every_phase": min(rg, 1.41 / e_all), "P_every_second_phase": min(rg, 1.41 / e_2nd)}
    out["pipeline"] = want
    for basis in ("own", "frozen"):
        b = out[basis]
        b["rel_diff_to_pipeline"] = {
            "rho_geo": b["rho_geo"] / want["rho_geo"] - 1, "rho_S2": b["rho_S2"] / want["rho_S2"] - 1,
            "kappa_exact": b["kappa_exact"] / want["kappa_exact"] - 1,
            "E_perp_every_phase": b["E_perp_every_phase"] / want["E_perp"] - 1,
            "E_perp_every_second_phase": b["E_perp_every_second_phase"] / want["E_perp"] - 1,
            "P_every_phase": b["P_every_phase"] / want["P"] - 1}
    return out


def main():
    import pandas as pd
    picks = [("dev_opened", 0), ("dev_R4", 0), ("dev_R3", None), ("dev_L", None), ("dev_H", None)]
    res = {"status": "DEVELOPMENT PHASE: development orbits of the rehearsal; nothing here is a test result", "orbits": {}}
    for s, _ in picks:
        rows = {}
        for line in open(REH / s / "prep.jsonl"):
            r = json.loads(line)
            rows[r["id"]] = r
        pred = pd.read_csv(REH / s / "predictions.csv")
        pred = pred[(pred["linearly_stable"] == 1) & (pred["twist_status"] == "ok")]
        if s == "dev_L":
            pred = pred[pred["PE_binds"] == 1]            # an orbit on which the cap binds
        p = pred.iloc[0]
        want = {k: float(p[k]) for k in ("rho_geo", "rho_S2", "kappa_exact", "E_perp", "P", "K", "m_1", "m_2", "rho_geo_K1")}
        print("DEVELOPMENT PHASE:", s, flush=True)
        res["orbits"][f"{s}#{pred.index[0]}"] = one_orbit(rows[p["orbit_id"]], want)
        o = res["orbits"][f"{s}#{pred.index[0]}"]
        print("   K, m own:", o["K_own"], o["m_own"], " pipeline:", want["K"], want["m_1"], want["m_2"], flush=True)
        for b in ("own", "frozen"):
            print("   basis", b, {k: f"{v:+.2e}" for k, v in o[b]["rel_diff_to_pipeline"].items()}, flush=True)
    pathlib.Path(sys.argv[1]).write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
