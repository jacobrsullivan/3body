#!/usr/bin/env python
"""Round 3, protocol 8.4 step 5 (c): independent recomputation of the PREDICTED radii of the
earliest 10 in-scope orbits of each of the six test sets.

Written from the text of PROTOCOL_ROUND3.md (sections 2, 3.2, 3.3, 3.4, 3.6, Appendix A) only.
It imports nothing from experiments/110_round3_test and from no generator module.  From the
frozen library it uses three building blocks and nothing else:

  rfi.dynamics.propagate            the flow on a time grid (heyoka, tolerance 1e-18)
  rfi.dynamics.integrator(2, 1)     the flow with the variational equations of order 1
  rfi.neighbourhood.normal_basis    the frozen basis of the reduced normal space (variant
                                    "frozen" only; the variant "own" builds its own basis)

Inputs: results/110_round3_test/test_run/<set>/selection.json, predictions.csv (columns
orbit_id and in_scope ONLY: to fix which orbits are recomputed) and prep.jsonl (the stored
preparation rows).  No value of a predicted radius is read here; the comparison with the
script is made afterwards by compare_c.py.

Output: one JSON line per orbit into the file given by --out (default: own_values.jsonl in
results/110_round3_test/recompute/c_predicted_radii/).

Run:  PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B \
        experiments/119_round3_recompute/c_predicted_radii/recompute_c.py --workers 3
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np

if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("RFI_UNSEAL_LOCKBOX is set: refused")

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))

from rfi import dynamics  # noqa: E402  (frozen integrator)
from rfi.neighbourhood import normal_basis as frozen_normal_basis  # noqa: E402

TEST = ROOT / "results" / "110_round3_test" / "test_run"
OUT = ROOT / "results" / "110_round3_test" / "recompute" / "c_predicted_radii"
SETS = ["A", "D", "C2", "L", "H", "U"]
N_EARLIEST = 10

# ---- registered numbers, typed in from Appendix A of PROTOCOL_ROUND3.md -----------------------
F_ORDER = {1: 0.25, 2: 0.25, 3: 0.5, 4: 1.0}
C_E = 1.41
MAX_ORDER = 4
N_STEPS = 32768            # equal time steps of the orbit (section 3.2, step 1)
N_PHASES = 2048
CLOUD_N, CLOUD_SEED = 128, [20261228, 1]     # cloud of rho_geo and E_perp
PHASE_STRIDE = 2                             # every 2nd of the 2048 phases
E_NDIR = 180
TURN_FLOOR = 1e-6
K_MAX = 6
K_MISMATCH = 1e-4
HALF = 0.5 * (1.0 - 1e-12)

PAIRS = ((0, 1), (0, 2), (1, 2))
DIM = 2

#: fixed 12 x 4 matrix from which the variant "own" builds its basis (my own choice; any
#: matrix of full rank would do)
OWN_SEED = [119, 3]


# ------------------------------------------------------------------------------------------------
# which orbits
# ------------------------------------------------------------------------------------------------

def earliest_in_scope(set_name, n=N_EARLIEST):
    """The earliest n in-scope orbits in selection order, determined in two ways that must agree:
    (i) selection.json: the entries with selected = true and group = "in_scope", in the order of
        the key walk_index;
    (ii) predictions.csv: the rows with in_scope = 1, in file order."""
    sel = json.load(open(TEST / set_name / "selection.json"))
    ents = [e for e in sel["entries"] if e["selected"] and e["group"] == "in_scope"]
    ents.sort(key=lambda e: e["walk_index"])
    ids_sel = [e["id"] for e in ents]
    with open(TEST / set_name / "predictions.csv", newline="") as f:
        ids_csv = [r["orbit_id"] for r in csv.DictReader(f) if r["in_scope"] == "1"]
    info = {
        "n_in_scope_selection_json": len(ids_sel),
        "n_in_scope_predictions_csv": len(ids_csv),
        "the_two_orders_agree_on_all_in_scope_orbits": ids_sel == ids_csv,
        "the_two_orders_agree_on_the_earliest": ids_sel[:n] == ids_csv[:n],
        "walk_index_of_the_earliest": [e["walk_index"] for e in ents[:n]],
    }
    return ids_sel[:n], info


def prep_rows(set_name, ids):
    want = set(ids)
    rows = {}
    with open(TEST / set_name / "prep.jsonl") as f:
        for line in f:
            d = json.loads(line)
            if d.get("id") in want:
                if d["id"] in rows:
                    raise RuntimeError(f"two preparation rows for {d['id']}")
                rows[d["id"]] = d
    missing = want - set(rows)
    if missing:
        raise RuntimeError(f"no preparation row for {sorted(missing)}")
    return rows


# ------------------------------------------------------------------------------------------------
# own mechanics (plane, G = 1; state = positions body by body, then velocities)
# ------------------------------------------------------------------------------------------------

def split(x):
    x = np.asarray(x, dtype=float)
    return x[:6].reshape(3, 2), x[6:].reshape(3, 2)


def accel(q, m):
    a = np.zeros((3, 2))
    for i in range(3):
        for j in range(3):
            if i != j:
                d = q[j] - q[i]
                a[i] += m[j] * d / (d @ d) ** 1.5
    return a


def rhs(x, m):
    q, v = split(x)
    return np.concatenate([v.ravel(), accel(q, m).ravel()])


def rot_state(angle):
    c, s = math.cos(angle), math.sin(angle)
    return np.kron(np.eye(6), np.array([[c, -s], [s, c]]))


def omega_matrix(m):
    """J with Omega(a, b) = a^T J b = sum_i m_i (a_q,i . b_v,i - a_v,i . b_q,i)."""
    mm = np.diag(np.repeat(np.asarray(m, dtype=float), 2))
    z = np.zeros((6, 6))
    return np.block([[z, mm], [-mm, z]])


def stretch(q):
    """g = (sum over the three pairs of r_ij^-2)^(-3/4); q of shape (..., 3, 2)."""
    s = 0.0
    for i, j in PAIRS:
        d = q[..., j, :] - q[..., i, :]
        s = s + 1.0 / np.sum(d * d, axis=-1)
    return s ** -0.75


def shape_jacobian(x, ell):
    """3 x 12 matrix of partial derivatives of (r_12, r_13, r_23) / ell."""
    q, _ = split(x)
    S = np.zeros((3, 12))
    for row, (i, j) in enumerate(PAIRS):
        d = q[i] - q[j]
        r = math.sqrt(d @ d)
        S[row, 2 * i:2 * i + 2] = d / r / ell
        S[row, 2 * j:2 * j + 2] = -d / r / ell
    return S


def own_normal_basis(x, m, ell, u, seed_matrix):
    """Own basis of the reduced normal space at x, orthonormal in the scale-free norm
    |d|^2 = sum_i (m_i / M) (|dq_i|^2 / ell^2 + |dv_i|^2 / u^2).

    Conditions on a displacement d (section 3.2, "Reduced normal space"):
      keeps the centre of mass (2), the mean velocity (2), the energy (1) and the angular
      momentum (1) to lowest order: grad . d = 0;
      orthogonal in the norm to the flow direction and to the rotation direction: s^T G d = 0.
    Construction: the fixed 12 x 4 matrix `seed_matrix` is projected onto the space (in the
    coordinates y = G^(1/2) d, where the norm is Euclidean) and made orthonormal by a QR step.
    This is a different basis of the same 4-dimensional space than the frozen function gives."""
    m = np.asarray(m, dtype=float)
    mt = m.sum()
    q, v = split(x)
    a = accel(q, m)
    gdiag = np.concatenate([np.repeat(m / mt, 2) / ell ** 2, np.repeat(m / mt, 2) / u ** 2])
    sg = np.sqrt(gdiag)
    rows = []
    for c in range(2):                       # centre of mass
        g = np.zeros(12)
        g[c:6:2] = m
        rows.append(g)
    for c in range(2):                       # total momentum (mean velocity)
        g = np.zeros(12)
        g[6 + c::2] = m
        rows.append(g)
    # energy  E = sum m v^2 / 2 - sum m_i m_j / r_ij:  dE/dq_i = -m_i a_i,  dE/dv_i = m_i v_i
    rows.append(np.concatenate([(-m[:, None] * a).ravel(), (m[:, None] * v).ravel()]))
    # angular momentum  L = sum m (x vy - y vx)
    gq = np.column_stack([m * v[:, 1], -m * v[:, 0]])
    gv = np.column_stack([-m * q[:, 1], m * q[:, 0]])
    rows.append(np.concatenate([gq.ravel(), gv.ravel()]))
    cons = np.array(rows) / sg[None, :]      # conditions grad . d = 0 in the coordinates y
    flow = np.concatenate([v.ravel(), a.ravel()])
    perp = lambda b: np.column_stack([-b[:, 1], b[:, 0]])  # noqa: E731
    rotd = np.concatenate([perp(q).ravel(), perp(v).ravel()])
    symm = np.array([flow, rotd]) * sg[None, :]   # conditions s^T G d = 0 in the coordinates y
    A = np.vstack([cons, symm])
    A = A / np.linalg.norm(A, axis=1)[:, None]
    Qa, Ra = np.linalg.qr(A.T)               # 12 x 8, columns span the excluded directions
    rdiag = np.abs(np.diag(Ra))
    if rdiag.min() < 1e-9 * rdiag.max():
        raise RuntimeError("the eight conditions are not independent at this point")
    Z = seed_matrix - Qa @ (Qa.T @ seed_matrix)
    Z = Z - Qa @ (Qa.T @ Z)                  # second pass against rounding
    Qz, _ = np.linalg.qr(Z)
    return Qz / sg[:, None]


# ------------------------------------------------------------------------------------------------
# section 3.2: phases, states, Jacobians, weights, mode vectors
# ------------------------------------------------------------------------------------------------

def phase_times(x0, m, T):
    """Steps 1: 32,768 equal time steps; stretched time by the trapezoid sum of dt / g; 2,048
    phases equally spaced in the stretched time from the starting state; their times by linear
    interpolation between the steps."""
    tgrid = T * np.arange(N_STEPS + 1) / N_STEPS
    arr = dynamics.propagate(x0, m, None, DIM, grid=tgrid, tol=1e-18)
    g = stretch(arr[:, :6].reshape(-1, 3, 2))
    dt = np.diff(tgrid)
    s = np.concatenate([[0.0], np.cumsum(0.5 * dt * (1.0 / g[:-1] + 1.0 / g[1:]))])
    targets = s[-1] * np.arange(N_PHASES) / N_PHASES
    return np.interp(targets, s, tgrid), float(s[-1])


def states_and_jacobians(x0, m, times):
    """Step 2: state and Jacobian of the flow from the start at the given increasing times
    (variational equations of order 1, tolerance 1e-18)."""
    ta = dynamics.integrator(DIM, 1, 0, 1e-18)
    ta.time = 0.0
    ta.pars[:] = m
    ta.state[:12] = x0
    ta.state[12:] = np.eye(12).ravel()
    out = np.asarray(ta.propagate_grid(np.asarray(times, dtype=float))[-1])
    if out.shape[0] != len(times):
        raise RuntimeError("the integration stopped before the end of the grid")
    return out[:, :12].copy(), out[:, 12:].reshape(-1, 12, 12).copy()


def mode_vectors(M, m, omega):
    """Step 4: for j = 1, then j = 2, the eigenvector of M whose eigenvalue is nearest
    exp(2 pi i omega_j) among those not yet taken, scaled to |Omega(Re v, Im v)| = 1/2."""
    lam, V = np.linalg.eig(M)
    J = omega_matrix(m)
    taken, vs, info = [], [], []
    for j in range(2):
        target = np.exp(2j * np.pi * omega[j])
        dist = np.abs(lam - target)
        dist[taken] = np.inf
        idx = int(np.argmin(dist))
        taken.append(idx)
        v = V[:, idx]
        om = float(v.real @ J @ v.imag)
        vs.append(v / math.sqrt(2.0 * abs(om)))
        info.append({"eigenvalue_distance": float(dist[idx]), "sign_of_Omega": int(np.sign(om)),
                     "residual": float(np.linalg.norm(M @ v - lam[idx] * v) / np.linalg.norm(v))})
    return vs, info


# ------------------------------------------------------------------------------------------------
# K and m, calculation A of section 3.2 (own implementation)
# ------------------------------------------------------------------------------------------------

def cover_A(x0, m, T, ell, u, vs, omega):
    def scaled(x):
        q, v = split(x)
        return np.concatenate([(q[:, 0] + 1j * q[:, 1]) / ell, (v[:, 0] + 1j * v[:, 1]) / u])

    z0 = scaled(x0)
    best, table = 1, {}
    for K in range(2, K_MAX + 1):
        xk = dynamics.propagate(x0, m, T / K, DIM, tol=1e-18)
        zk = scaled(xk)
        ang = float(np.angle(np.sum(np.conj(z0) * zk)))
        mis = float(np.max(np.abs(zk * np.exp(-1j * ang) - z0)))
        table[K] = {"angle": ang, "mismatch": mis}
        if mis < K_MISMATCH:
            best = K
    ms, res = [0, 0], [0.0, 0.0]
    if best > 1:
        _, PhiK = dynamics.flow_and_jacobian(x0, m, T / best, DIM, tol=1e-18)
        MK = rot_state(-table[best]["angle"]) @ PhiK
        for j in range(2):
            v = vs[j]
            lamj = (np.conj(v) @ (MK @ v)) / (np.conj(v) @ v)       # eigenvalue read with the mode vector
            res[j] = float(np.linalg.norm(MK @ v - lamj * v) / np.linalg.norm(v))
            omp = (np.angle(lamj) / (2 * np.pi)) % 1.0              # angle of the primitive orbit
            mj = best * omp - omega[j]                              # omega = K omega' - m
            ms[j] = int(round(mj)) % best
            res[j] = max(res[j], abs(mj - round(mj)))
    return best, ms, table, res


# ------------------------------------------------------------------------------------------------
# section 3.3: rho_geo
# ------------------------------------------------------------------------------------------------

def resonance_vectors():
    out = []
    for k1 in range(-MAX_ORDER, MAX_ORDER + 1):
        for k2 in range(-MAX_ORDER, MAX_ORDER + 1):
            o = abs(k1) + abs(k2)
            if not 0 < o <= MAX_ORDER:
                continue
            lead = k1 if k1 != 0 else k2
            if lead > 0:
                out.append((k1, k2))
    out.sort(key=lambda k: (abs(k[0]) + abs(k[1]), -k[0], -k[1]))
    assert len(out) == 20
    return out


KVECS = resonance_vectors()


def lines(omega, tau, A_u, K, mK):
    """Step 1 of section 3.3.  Returns the list of lines: (g vector, order, (k1, k2, n) reduced)."""
    tau = np.asarray(tau, dtype=float)
    raw = {}
    for k1, k2 in KVECS:
        y = k1 * omega[0] + k2 * omega[1]
        c = (k1 * mK[0] + k2 * mK[1]) % K
        n0 = -c + K * math.floor((y + c) / K)       # largest admitted whole number <= y
        for n in (n0, n0 + K):
            assert (n + k1 * mK[0] + k2 * mK[1]) % K == 0
            d = n - y
            if d == 0.0:
                continue
            gg = math.gcd(math.gcd(abs(k1), abs(k2)), abs(n))
            key = (k1 // gg, k2 // gg, n // gg)
            order = abs(k1) + abs(k2)
            gvec = (tau * A_u).T @ np.array([k1, k2], dtype=float) / d
            if key not in raw or order < raw[key][1]:
                raw[key] = (gvec, order)
    return [(g, o, key) for key, (g, o) in raw.items()]


def half_weight_level(values, weights):
    """The value that rays of weight 1/2 reach or exceed: rays sorted by decreasing value (a sort
    that keeps the order of equal values), the earliest position at which the cumulated weight
    reaches 1/2 x (1 - 1e-12)."""
    order = np.argsort(-values, kind="stable")
    cw = np.cumsum(weights[order])
    pos = int(np.searchsorted(cw, HALF, side="left"))
    pos = min(pos, len(values) - 1)
    return float(values[order][pos])


def cloud_directions():
    xi = np.random.default_rng(CLOUD_SEED).standard_normal((CLOUD_N, 4))
    return xi / np.linalg.norm(xi, axis=1)[:, None]


def rays(c1, c2, w):
    """Amplitudes |xi_d . c_j(phi_g)| for every second phase and every direction, and the weight
    of each ray (w_g, normalised to sum 1).  Ray order: phase by phase, direction by direction."""
    xi = cloud_directions()
    idx = np.arange(0, N_PHASES, PHASE_STRIDE)
    a1 = np.abs(c1[idx] @ xi.T)          # (1024, 128)
    a2 = np.abs(c2[idx] @ xi.T)
    wr = np.repeat(w[idx], CLOUD_N)
    return a1.ravel(), a2.ravel(), wr / wr.sum()


def rho_geo(a1, a2, wr, sigma, A_u, line_list):
    act = np.stack([2 * np.pi * sigma[0] * a1 ** 2 / A_u, 2 * np.pi * sigma[1] * a2 ** 2 / A_u], axis=1)
    lam = np.full(len(a1), -np.inf)
    for g, order, _ in line_list:
        lam = np.maximum(lam, (act @ g) / F_ORDER[order])
    level = half_weight_level(lam, wr)
    return (level ** -0.5 if level > 0 else math.inf), level


# ------------------------------------------------------------------------------------------------
# section 3.4: E_perp
# ------------------------------------------------------------------------------------------------

def shape_points(X, PhiV1, PhiV2, m, ell):
    """Steps 1 to 3 of section 3.4: the points (h_1, h_2) of all phases that are no turning
    points and of the 180 directions; also the number of turning points."""
    n = len(X)
    tang = np.zeros((n, 3))
    sv1 = np.zeros((n, 3), dtype=complex)
    sv2 = np.zeros((n, 3), dtype=complex)
    for g in range(n):
        S = shape_jacobian(X[g], ell)
        tang[g] = S @ rhs(X[g], m)
        sv1[g] = S @ PhiV1[g]
        sv2[g] = S @ PhiV2[g]
    tn = np.linalg.norm(tang, axis=1)
    keep = tn >= TURN_FLOOR * tn.max()
    alpha = np.pi * (np.arange(E_NDIR) + 0.5) / E_NDIR
    ca, sa = np.cos(alpha), np.sin(alpha)
    pts = []
    for g in np.nonzero(keep)[0]:
        t = tang[g]
        b = np.array([0.0, 1.0, 0.0]) if abs(t[0]) >= 0.9 * tn[g] else np.array([1.0, 0.0, 0.0])
        e1 = np.cross(t, b)
        e1 = e1 / np.linalg.norm(e1)
        e2 = np.cross(t / tn[g], e1)
        nk = ca[:, None] * e1[None, :] + sa[:, None] * e2[None, :]       # (180, 3)
        pts.append(np.column_stack([np.abs(nk @ sv1[g]), np.abs(nk @ sv2[g])]))
    return np.vstack(pts), int(n - keep.sum())


def pareto_front(pts):
    """Points of the set that are not dominated in both coordinates.  The largest value of
    a_1 h_1 + a_2 h_2 with a_1, a_2 >= 0 over the set is reached on this subset, so the
    maximum over the subset equals the maximum over all points exactly."""
    order = np.lexsort((-pts[:, 1], -pts[:, 0]))      # by decreasing h_1, then decreasing h_2
    p = pts[order]
    best = np.maximum.accumulate(p[:, 1])
    keep = np.ones(len(p), dtype=bool)
    keep[1:] = p[1:, 1] > best[:-1]
    return p[keep]


def e_perp(a1, a2, wr, pts):
    front = pareto_front(pts)
    A = np.full(len(a1), -np.inf)
    step = 64
    for i in range(0, len(front), step):
        f = front[i:i + step]
        A = np.maximum(A, np.max(a1[:, None] * f[None, :, 0] + a2[:, None] * f[None, :, 1], axis=1))
    A = 2.0 * A
    return half_weight_level(A, wr), len(front)


# ------------------------------------------------------------------------------------------------
# section 3.6: rho_S2 (comparator C1)
# ------------------------------------------------------------------------------------------------

def rho_S2(omega, sigma, tau, A_u, kappa):
    tau = np.asarray(tau, dtype=float)
    best, pair = math.inf, None
    for k1, k2 in KVECS:
        y = k1 * omega[0] + k2 * omega[1]
        k0 = round(y)                       # Python: an exact half goes to the even number
        d = k0 - y
        for j in range(2):
            a = tau[0, j] * k1 + tau[1, j] * k2
            if a == 0.0:
                continue
            if (d / a) * sigma[j] >= 0 and abs(d / a) < best:
                best, pair = abs(d / a), (k1, k2, k0, j + 1)
    if pair is None:
        return None, None, None
    S2 = best / A_u
    return math.sqrt(S2 * A_u / (2 * np.pi * kappa)), S2, pair


# ------------------------------------------------------------------------------------------------
# one orbit
# ------------------------------------------------------------------------------------------------

def compute_orbit(job):
    set_name, pos, row = job
    t0 = time.process_time()
    orb, tw = row["orb"], row["twist"]
    oid = row["id"]
    m = np.array(orb["masses"], dtype=float)
    x0 = np.array(orb["state0"], dtype=float)
    T, theta = float(orb["period"]), float(orb["relative_rotation"])
    ell, u = float(orb["ell"]), float(orb["u"])
    omega = [float(a) for a in tw["omega"]]
    sigma = [int(a) for a in tw["sigma"]]
    tau = np.array(tw["tau"], dtype=float)
    A_u = float(tw["action_unit"])
    out = {"set": set_name, "position_among_in_scope": pos, "orbit_id": oid,
           "inputs": {"period": T, "relative_rotation": theta, "ell": ell, "u": u,
                      "omega": omega, "sigma": sigma, "tau": tau.tolist(), "action_unit": A_u,
                      "twist_status": tw.get("status")}}

    # section 3.2, steps 1 to 3
    tph, s_total = phase_times(x0, m, T)
    X, Phi = states_and_jacobians(x0, m, np.concatenate([tph, [T]]))
    XT, PhiT = X[-1], Phi[-1]
    X, Phi = X[:-1], Phi[:-1]
    gph = stretch(X[:, :6].reshape(-1, 3, 2))
    w = gph / gph.sum()
    closure = float(np.max(np.abs(rot_state(-theta) @ XT - x0)))

    # step 4
    M = rot_state(-theta) @ PhiT
    vs, vinfo = mode_vectors(M, m, omega)
    J = omega_matrix(m)
    PhiV1 = Phi @ vs[0]
    PhiV2 = Phi @ vs[1]
    JPhiV1 = PhiV1 @ J.T
    JPhiV2 = PhiV2 @ J.T

    # K and m (calculation A)
    K, mK, ktable, kres = cover_A(x0, m, T, ell, u, vs, omega)
    line_list = lines(omega, tau, A_u, K, mK)

    # section 3.4, steps 1 to 3 (independent of the basis)
    pts, n_turn = shape_points(X, PhiV1, PhiV2, m, ell)

    out["common"] = {
        "stretched_period": s_total, "closure_of_my_integration": closure,
        "mode_vectors": vinfo, "sigma_from_Omega_equals_stored": [vinfo[j]["sign_of_Omega"] == sigma[j] for j in range(2)],
        "K": K, "m_mod_K": mK, "K_table": {str(k): v for k, v in ktable.items()}, "m_residual": kres,
        "n_lines": len(line_list),
        "lines": [[list(key), order] for _, order, key in line_list],
        "E_perp_turning_points": n_turn, "n_shape_points": int(len(pts)),
    }

    seed_matrix = np.random.default_rng(OWN_SEED).standard_normal((12, 4))
    gdiag = np.concatenate([np.repeat(m / m.sum(), 2) / ell ** 2, np.repeat(m / m.sum(), 2) / u ** 2])
    variants = {}
    for name in ("own", "frozen"):
        c1 = np.zeros((N_PHASES, 4), dtype=complex)
        c2 = np.zeros((N_PHASES, 4), dtype=complex)
        ortho = 0.0
        span = 0.0
        for g in range(N_PHASES):
            if name == "own":
                B = own_normal_basis(X[g], m, ell, u, seed_matrix)
            else:
                B = frozen_normal_basis(X[g], m, DIM, ell, u)
                if g % 64 == 0:
                    Bo = own_normal_basis(X[g], m, ell, u, seed_matrix)
                    R = Bo.T @ (gdiag[:, None] * B)       # must be an orthogonal 4 x 4 matrix
                    span = max(span, float(np.max(np.abs(R.T @ R - np.eye(4)))))
            if B.shape != (12, 4):
                raise RuntimeError(f"basis of shape {B.shape} at phase {g}")
            if g % 64 == 0:
                ortho = max(ortho, float(np.max(np.abs(B.T @ (gdiag[:, None] * B) - np.eye(4)))))
            c1[g] = B.T @ JPhiV1[g]
            c2[g] = B.T @ JPhiV2[g]
        kap1 = float(np.sum(w * np.sum(np.abs(c1) ** 2, axis=1)) / 4.0)
        kap2 = float(np.sum(w * np.sum(np.abs(c2) ** 2, axis=1)) / 4.0)
        kappa = kap1 + kap2
        rs2, S2, pair = rho_S2(omega, sigma, tau, A_u, kappa)
        a1, a2, wr = rays(c1, c2, w)
        rg, level = rho_geo(a1, a2, wr, sigma, A_u, line_list)
        ep, n_front = e_perp(a1, a2, wr, pts)
        cap = C_E / ep if ep > 0 and math.isfinite(ep) else None
        P = min(rg, cap) if cap is not None else None
        variants[name] = {
            "kappa_1": kap1, "kappa_2": kap2, "kappa_exact": kappa,
            "rho_S2": rs2, "S2": S2, "S2_pair": pair,
            "rho_geo": rg, "level_lambda": level, "E_perp": ep, "cap_E": cap, "P": P,
            "cap_binds": bool(cap is not None and cap < rg),
            "n_front_points": n_front,
            "basis_orthonormality_defect": ortho,
            "span_defect_against_own_basis": span if name == "frozen" else None,
        }
    out["variants"] = variants
    out["cpu_seconds"] = time.process_time() - t0
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--sets", default=",".join(SETS))
    ap.add_argument("--n", type=int, default=N_EARLIEST)
    ap.add_argument("--out", default=str(OUT / "own_values.jsonl"))
    ap.add_argument("--order-out", default=str(OUT / "selection_order.json"))
    args = ap.parse_args()
    if not 1 <= args.workers <= 3:
        raise SystemExit("--workers must be 1, 2 or 3")
    out_path = Path(args.out)
    if out_path.exists():
        raise SystemExit(f"{out_path} exists: refused (nothing is overwritten)")
    jobs, order_info = [], {}
    for s in args.sets.split(","):
        ids, info = earliest_in_scope(s, args.n)
        info["earliest"] = ids
        order_info[s] = info
        rows = prep_rows(s, ids)
        for pos, oid in enumerate(ids):
            jobs.append((s, pos, rows[oid]))
    if args.order_out and not Path(args.order_out).exists():
        with open(args.order_out, "w") as f:
            json.dump(order_info, f, indent=1)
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
