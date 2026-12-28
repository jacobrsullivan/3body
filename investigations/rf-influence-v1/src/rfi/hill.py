"""Candidate C1: linear stability from the Fourier table ("rhythm table") of the tidal field.

Conventions
-----------
Mass-weighted displacement xi_i = sqrt(m_i) dq_i. Neighbours of an orbit q(t) obey

    xi'' = G(t) xi ,     G_ij = sqrt(m_i m_j) B_ij (i != j),   G_ii = - sum_j m_j B_ij ,
    B_ij = I / r_ij^3 - 3 d d^T / r_ij^5 ,  d = q_j - q_i .

G is real symmetric; a POSITIVE eigenvalue of G is a REPELLING direction. In the plane
tr G = sum_{i<j} (m_i + m_j) / r_ij^3 > 0 at every instant; in space tr G = 0.

Centre of mass. The three translations are exact null vectors of G(t) at every time, so they are
removed by a constant orthonormal basis (planar: 6 -> d = 4 coordinates, space: 9 -> d = 6).

Orbits periodic up to a rotation by theta about the z axis: q(t + T) = R(theta) q(t). In the frame
turning at the rate w = (theta + 2 pi frame_turns) / T the orbit is T-periodic, and with
zeta = R(-w t) xi, pi = zeta' + w J zeta (J the generator of the rotation):

    d/dt (zeta, pi) = A(t) (zeta, pi) ,     A = [[-w J, I], [Gt(t), -w J]] ,

Gt the tidal matrix evaluated at the rotated-back positions. The -w J blocks carry the Coriolis
and centrifugal terms. The multipliers exp(mu T) of this T-periodic system are the eigenvalues of
the twisted monodromy matrix R(-theta) dPhi_T used by rfi.stability and rfi.labels.

Regularised clock (experiment 001). dt = g dtau, g = (sum over pairs of 1 / r_ij)^(-p). In tau
the generator is g(tau) A(t(tau)), periodic with period Ttau = int_0^T dt / g. The multipliers
over one period do not depend on the clock. The table read by the candidate is then the pair
(g_k, (g Gt)_k) of Fourier coefficients in tau; p = 0 is plain time (g = 1).

Two truncations, kept separate (notes/04 section 1)
---------------------------------------------------
K : INFORMATION. Only harmonics |k| <= K of the table are read; the rest are set to zero.
    K = None reads every harmonic the sampling supplies.
N : NUMERICS. Hill's matrix keeps the Bloch harmonics |k| <= N of the solution. For a fixed K the
    limit N -> infinity is the exact Floquet problem of the K-truncated field. That limit is also
    available without any N from `floquet_ode` (direct integration of the truncated linear field).

Verdict
-------
Never from the largest real part of an exponent. The stability indices come from the power sums

    p_k = sum over one lattice cell of exp(k mu T)  -  (symmetry-forced contribution) ,

the second term from rfi.stability.trivial_power_sum minus the removed centre-of-mass part. The
cell sum uses a partition-of-unity window in Im mu (trapezoid: 1 for |Im mu| <= W/4, falling
linearly to 0 at 3W/4), so an exponent sitting on the edge of the strip |Im mu| = W/2 is counted
once whatever the rounding. No step looks at a reference answer; the symmetry-forced multipliers
are not identified, their known sum is subtracted.
"""
from __future__ import annotations

import functools
import math

import heyoka as hy
import numpy as np

from . import dynamics as dyn
from . import labels as lab
from . import stability as stab

NB = 3
PAIRS = ((0, 1), (0, 2), (1, 2))
OVERFLOW_LOG = 600.0          # |Re mu| T (or log of the monodromy norm) above which exp overflows


# --------------------------------------------------------------------------------------------
# tidal field
# --------------------------------------------------------------------------------------------

def weighted_tidal(q, masses, dim: int):
    """Mass-weighted tidal matrix G (xi'' = G xi). q: (..., 3, dim) -> (..., 3 dim, 3 dim)."""
    q = np.asarray(q, dtype=float).reshape(-1, NB, dim)
    m = np.asarray(masses, dtype=float)
    ns, n = q.shape[0], NB * dim
    G = np.zeros((ns, n, n))
    eye = np.eye(dim)
    for i, j in PAIRS:
        d = q[:, j] - q[:, i]
        r2 = np.einsum("sa,sa->s", d, d)
        r3 = r2 ** 1.5
        B = eye[None] / r3[:, None, None] - 3.0 * d[:, :, None] * d[:, None, :] / (r2 * r3)[:, None, None]
        si, sj = slice(dim * i, dim * i + dim), slice(dim * j, dim * j + dim)
        G[:, si, sj] += math.sqrt(m[i] * m[j]) * B
        G[:, sj, si] += math.sqrt(m[i] * m[j]) * B
        G[:, si, si] -= m[j] * B
        G[:, sj, sj] -= m[i] * B
    return G


def com_basis(masses, dim: int):
    """Constant orthonormal basis (3 dim x 2 dim) of the complement of the three (two)
    translations in mass-weighted coordinates. It has the form b (x) I_dim, so it commutes with
    rotations of the whole system."""
    s = np.sqrt(np.asarray(masses, dtype=float))
    u = s / np.linalg.norm(s)
    b1 = np.array([s[1], -s[0], 0.0])
    b1 /= np.linalg.norm(b1)
    b2 = np.cross(u, b1)
    return np.kron(np.stack([b1, b2], axis=1), np.eye(dim))


def rotation_generator(dim: int, blocks: int):
    """J = I_blocks (x) j, j the generator of rotations about z acting on one body's coordinates."""
    j = np.zeros((dim, dim))
    j[0, 1], j[1, 0] = -1.0, 1.0
    return np.kron(np.eye(blocks), j)


def inverse_distance_sum(q, dim: int):
    q = np.asarray(q, dtype=float).reshape(-1, NB, dim)
    return sum(1.0 / np.linalg.norm(q[:, j] - q[:, i], axis=1) for i, j in PAIRS)


# --------------------------------------------------------------------------------------------
# sampling the orbit, in plain time or in the regularised clock
# --------------------------------------------------------------------------------------------

def _u_expr(q, dim):
    u = hy.expression(0.0)
    for i, j in PAIRS:
        r2 = hy.expression(0.0)
        for c in range(dim):
            dlt = q[dim * j + c] - q[dim * i + c]
            r2 = r2 + dlt * dlt
        u = u + r2 ** -0.5
    return u


@functools.lru_cache(maxsize=None)
def _clock_length_integrator(dim: int, tol: float = 1e-18):
    """Physical-time flow with one extra state: dtau/dt = U^p (U = sum of 1/r_ij, p = par[3])."""
    q, _ = dyn._vars(dim)
    tau = hy.make_vars("tau_clock")
    sys = dyn.system(dim) + [(tau, _u_expr(q, dim) ** hy.par[3])]
    return hy.taylor_adaptive(sys, [0.0] * (2 * NB * dim + 1), pars=[1.0] * NB + [1.0], tol=tol,
                              compact_mode=True)


@functools.lru_cache(maxsize=None)
def _clock_integrator(dim: int, tol: float = 1e-18):
    """Flow in the clock variable tau: d/dtau = g d/dt, g = U^(-p); extra state t(tau)."""
    q, v = dyn._vars(dim)
    tphys = hy.make_vars("t_phys")
    g = _u_expr(q, dim) ** (-hy.par[3])
    sys = [(lhs, g * rhs) for lhs, rhs in dyn.system(dim)] + [(tphys, g)]
    return hy.taylor_adaptive(sys, [0.0] * (2 * NB * dim + 1), pars=[1.0] * NB + [1.0], tol=tol,
                              compact_mode=True)


def clock_period(state0, masses, period, dim: int, p: float, tol: float = 1e-18) -> float:
    """Ttau = int_0^T (sum of 1/r_ij)^p dt."""
    if p == 0:
        return float(period)
    ta = _clock_length_integrator(dim, tol)
    ta.time = 0.0
    ta.pars[:] = list(masses) + [float(p)]
    ta.state[:] = list(state0) + [0.0]
    ta.propagate_until(float(period))
    return float(ta.state[-1])


def sample_orbit(state0, masses, period, dim: int, theta: float = 0.0, p: float = 0.0,
                 nsamples: int = 4096, frame_turns: int = 0, tol: float = 1e-18):
    """Sample one period at `nsamples` equispaced values of the clock variable.

    Returns a dict: q (ns, 3, dim) positions in the rotating frame (periodic), g (ns,) clock
    factor dt/dtau, t (ns,) physical time, Ttau, w, closure (max abs return error of the state,
    rotated back, after one period as integrated here) and time_closure (|t(Ttau) - T|)."""
    state0 = np.asarray(state0, dtype=float)
    n = 2 * NB * dim
    w = (float(theta) + 2.0 * np.pi * frame_turns) / float(period)
    if p == 0:
        grid = np.arange(nsamples + 1) * float(period) / nsamples
        traj = dyn.propagate(state0, masses, period, dim, grid=grid, tol=tol)
        t, ttau, tclo = grid, float(period), 0.0
    else:
        ttau = clock_period(state0, masses, period, dim, p, tol)
        ta = _clock_integrator(dim, tol)
        ta.time = 0.0
        ta.pars[:] = list(masses) + [float(p)]
        ta.state[:] = list(state0) + [0.0]
        out = np.asarray(ta.propagate_grid(np.arange(nsamples + 1) * ttau / nsamples)[-1])
        traj, t = out[:, :n], out[:, n]
        tclo = float(abs(t[-1] - period))
    end = traj[-1]
    if theta:
        end = dyn.rotation_matrix(-float(theta), dim) @ end
    closure = float(np.max(np.abs(end - state0)))
    q = traj[:nsamples, :NB * dim].reshape(nsamples, NB, dim).copy()
    t = np.asarray(t[:nsamples], dtype=float)
    if w:
        c, s = np.cos(w * t), np.sin(w * t)          # rotate back by -w t
        x, y = q[:, :, 0].copy(), q[:, :, 1].copy()
        q[:, :, 0] = c[:, None] * x + s[:, None] * y
        q[:, :, 1] = -s[:, None] * x + c[:, None] * y
    g = inverse_distance_sum(q, dim) ** (-float(p)) if p else np.ones(nsamples)
    return {"q": q, "g": g, "t": t, "Ttau": float(ttau), "w": w, "closure": closure,
            "time_closure": tclo, "p": float(p)}


# --------------------------------------------------------------------------------------------
# the table
# --------------------------------------------------------------------------------------------

class Table:
    """Fourier table of the field in the clock variable.

    gk[k]  : coefficient k of g(tau)                 (index k mod ns)
    gG[k]  : coefficient k of g(tau) Gt(tau), d x d  (centre of mass removed)
    Omega  : 2 pi / Ttau ;  w : frame rate in physical time ;  J : d x d rotation generator."""

    def __init__(self, gk, gG, Ttau, w, dim, masses, theta, zero_L, p, meta=None):
        self.gk, self.gG = gk, gG
        self.Ttau, self.w, self.dim = float(Ttau), float(w), int(dim)
        self.masses, self.theta, self.zero_L, self.p = list(masses), float(theta), bool(zero_L), float(p)
        self.ns, self.d = gG.shape[0], gG.shape[1]
        self.Omega = 2.0 * np.pi / self.Ttau
        self.J = rotation_generator(dim, self.d // dim)
        self.meta = meta or {}

    @property
    def kmax(self) -> int:
        """Largest harmonic the sampling can supply."""
        return (self.ns - 1) // 2

    def coeff(self, k: int, K: int | None = None):
        """(g_k, (gG)_k), zero when |k| > K."""
        if (K is not None and abs(k) > K) or abs(k) > self.kmax:
            return 0.0, np.zeros((self.d, self.d), dtype=complex)
        return self.gk[k % self.ns], self.gG[k % self.ns]

    def norms(self, kmax: int | None = None):
        """2-norms of (gG)_k, k = 0..kmax."""
        kmax = self.kmax if kmax is None else min(kmax, self.kmax)
        return np.array([np.linalg.norm(self.gG[k], 2) for k in range(kmax + 1)])

    def generator_block(self, k: int, K: int | None = None):
        """Fourier coefficient k of the first-order generator A(tau), 2d x 2d."""
        d = self.d
        g, gG = self.coeff(k, K)
        A = np.zeros((2 * d, 2 * d), dtype=complex)
        A[:d, :d] = A[d:, d:] = -self.w * g * self.J
        A[:d, d:] = g * np.eye(d)
        A[d:, :d] = gG
        return A

    def drop(self, harmonics):
        """Copy of the table with the listed harmonics (+k and -k) set to zero."""
        gk, gG = self.gk.copy(), self.gG.copy()
        for k in harmonics:
            for s in (k, -k):
                gk[s % self.ns] = 0.0
                gG[s % self.ns] = 0.0
        return Table(gk, gG, self.Ttau, self.w, self.dim, self.masses, self.theta, self.zero_L, self.p,
                     dict(self.meta))


def is_zero_L(state0, masses, dim: int) -> bool:
    L = dyn.angular_momentum(state0, masses, dim)
    scale = np.sum(np.abs(np.asarray(masses, dtype=float))) * (1.0 + np.max(np.abs(state0)))
    return bool(np.linalg.norm(L) < 1e-9 * scale)


def table(state0, masses, period, dim: int, theta: float = 0.0, p: float = 0.0, nsamples: int = 4096,
          frame_turns: int = 0, tol: float = 1e-18, zero_L: bool | None = None) -> Table:
    """Sample the orbit and return the Fourier table of (g, g Gt) with the centre of mass removed."""
    smp = sample_orbit(state0, masses, period, dim, theta, p, nsamples, frame_turns, tol)
    B = com_basis(masses, dim)
    G = weighted_tidal(smp["q"], masses, dim)
    Gr = np.einsum("ia,sij,jb->sab", B, G, B)
    gk = np.fft.fft(smp["g"]) / nsamples
    gG = np.fft.fft(smp["g"][:, None, None] * Gr, axis=0) / nsamples
    if zero_L is None:
        zero_L = is_zero_L(state0, masses, dim)
    rmin = min(float(np.min(np.linalg.norm(smp["q"][:, j] - smp["q"][:, i], axis=1))) for i, j in PAIRS)
    meta = {"closure": smp["closure"], "time_closure": smp["time_closure"], "nsamples": nsamples,
            "rmin_sampled": rmin,
            # harmonics that the orbit's own path (rotating frame, this clock) needs for 1e-6
            "H_path": harmonics_needed(np.fft.fft(smp["q"].reshape(nsamples, -1), axis=0), 1e-6),
            "H_tidal": harmonics_needed(gG, 1e-6)}
    return Table(gk, gG, smp["Ttau"], smp["w"], dim, masses, theta, zero_L, p, meta)


def table_auto(state0, masses, period, dim: int, theta: float = 0.0, p: float = 0.0, kcheck: int = 256,
               rtol: float = 1e-9, ns0: int = 2048, ns_max: int = 2 ** 18, **kw) -> Table:
    """Increase the sampling (x4) until the harmonics |k| <= kcheck stop changing: aliasing error
    below rtol times the largest harmonic. meta['table_err'] holds the last relative change and
    meta['table_converged'] says whether rtol was met before ns_max."""
    ns = max(ns0, 8 * kcheck)
    tab = table(state0, masses, period, dim, theta, p, ns, **kw)
    err = float("inf")
    while ns < ns_max:
        ns *= 4
        new = table(state0, masses, period, dim, theta, p, ns, **kw)
        ks = np.arange(-kcheck, kcheck + 1)
        dG = np.abs(new.gG[ks % new.ns] - tab.gG[ks % tab.ns]).max()
        dg = np.abs(new.gk[ks % new.ns] - tab.gk[ks % tab.ns]).max()
        err = float(max(dG / np.abs(new.gG[ks % new.ns]).max(), dg / np.abs(new.gk[ks % new.ns]).max()))
        tab = new
        if err <= rtol:
            break
    tab.meta["table_err"] = err
    tab.meta["table_converged"] = bool(err <= rtol)
    return tab


def harmonics_needed(coeffs, rel: float = 1e-6) -> int:
    """Smallest H such that the harmonics |k| > H of a sampled periodic signal hold less than
    `rel` of its oscillating part in the root-sum-square sense. `coeffs` is an FFT array
    (ns, ...) with coefficient k at index k mod ns. Returns -1 if the sampling cannot tell
    (H would exceed ns / 4)."""
    c = np.asarray(coeffs)
    ns = c.shape[0]
    half = (ns - 1) // 2
    c2 = (np.abs(c) ** 2).reshape(ns, -1).sum(axis=1)
    pw = c2[1:half + 1] + c2[:-half - 1:-1]
    tot = pw.sum()
    if tot == 0:
        return 0
    tail = np.concatenate([np.cumsum(pw[::-1])[::-1], [0.0]])     # tail[H] = power in harmonics > H
    ok = np.where(tail <= rel ** 2 * tot)[0]
    H = int(ok[0])
    return H if H <= ns // 4 else -1


# --------------------------------------------------------------------------------------------
# symmetry-forced contribution and the verdict
# --------------------------------------------------------------------------------------------

def com_power_sum(dim: int, theta: float, k: int) -> float:
    """Sum of lambda^k over the centre-of-mass multipliers that `com_basis` removes: in the plane
    4 at exp(+-i theta); in space those 4 plus 2 at 1 (z translation and boost)."""
    c = float(np.cos(k * theta))
    return 4.0 * c if dim == 2 else 2.0 + 4.0 * c


def reduced_trivial_power_sum(dim: int, zero_L: bool, theta: float, k: int) -> float:
    """Symmetry-forced contribution that is left after the centre of mass is removed."""
    return stab.trivial_power_sum(dim, zero_L, theta, k) - com_power_sum(dim, theta, k)


def n_pairs(dim: int, zero_L: bool) -> int:
    return (2 * NB * dim - stab.n_trivial(dim, zero_L)) // 2


def verdict_from_power_sums(traces, dim: int, zero_L: bool, theta: float, tol: float = 1e-6):
    """traces[k-1] = sum over all 2d multipliers of lambda^k (k = 1..npairs), real.
    Returns coeffs, rho, margin (rfi.labels definition) and the verdict: 'stable' if
    margin > tol, 'unstable' if margin < -tol, 'marginal' otherwise."""
    npairs = n_pairs(dim, zero_L)
    p = [float(np.real(traces[k - 1])) - reduced_trivial_power_sum(dim, zero_L, theta, k)
         for k in range(1, npairs + 1)]
    if not np.all(np.isfinite(p)):
        return {"coeffs": [float("nan")] * npairs, "rho": [], "margin": float("-inf"),
                "verdict": "unstable", "overflow": True}
    rho, coeffs = stab.stability_indices_from_power_sums(p, npairs)
    coeffs = [float(np.real(c)) for c in coeffs]
    rho = np.atleast_1d(np.asarray(rho, dtype=complex))
    margin = lab.margin_two_pairs(*coeffs) if npairs == 2 else lab.margin_from_rho(rho)
    verdict = "stable" if margin > tol else ("unstable" if margin < -tol else "marginal")
    return {"coeffs": coeffs, "rho": [[float(r.real), float(r.imag)] for r in rho],
            "margin": float(margin), "verdict": verdict, "overflow": False}


# --------------------------------------------------------------------------------------------
# route 1: Hill's matrix (N Bloch harmonics)
# --------------------------------------------------------------------------------------------

def hill_operator(tab: Table, N: int, K: int | None = None):
    """Hill's matrix H[k, m] = A_(k-m) - i k Omega delta_km I, |k|, |m| <= N, reading only the
    table harmonics |k - m| <= K. Size 2 d (2 N + 1)."""
    Kuse = 2 * N if K is None else min(K, 2 * N)
    if Kuse > tab.kmax:
        raise ValueError(f"table sampled with {tab.ns} points cannot supply harmonic {Kuse}")
    n2, nb = 2 * tab.d, 2 * N + 1
    H = np.zeros((nb, n2, nb, n2), dtype=complex)
    ar = np.arange(nb)
    for dk in range(-Kuse, Kuse + 1):
        blk = tab.generator_block(dk, K)
        rows = ar[(ar - dk >= 0) & (ar - dk < nb)]
        H[rows, :, rows - dk, :] = blk
    ks = np.arange(-N, N + 1)
    H[ar[:, None], np.arange(n2)[None, :], ar[:, None], np.arange(n2)[None, :]] -= 1j * ks[:, None] * tab.Omega
    return H.reshape(nb * n2, nb * n2)


def strip_window(im, Omega: float):
    """Partition-of-unity weight in Im mu: sum over lattice copies of w(x + l Omega) is 1."""
    x = np.abs(im) / Omega
    return np.clip((0.75 - x) / 0.5, 0.0, 1.0)


def floquet_hill(tab: Table, N: int, K: int | None = None, tol: float = 1e-6, vectors: bool = False):
    """Indices, margin and verdict from Hill's matrix of size N for the K-truncated table.

    Diagnostics (none uses a reference answer):
      weight_defect : (sum of window weights) - 2d; zero when the exponents near the real axis
                      form clean lattice rows
      imag_defect   : largest |imaginary part| of a power sum (zero for a real field)
      max_re_T      : largest Re(mu) T among windowed exponents (reported, never thresholded)
      tail_weight   : with vectors=True, largest share of a windowed eigenvector's weight carried
                      by the outer fifth of the harmonics (eigenvector spread)
      centroid      : with vectors=True, largest mean |k| of a windowed eigenvector."""
    H = hill_operator(tab, N, K)
    if vectors:
        mu, vec = np.linalg.eig(H)
    else:
        mu, vec = np.linalg.eigvals(H), None
    wts = strip_window(mu.imag, tab.Omega)
    sel = wts > 0
    mus, ws = mu[sel], wts[sel]
    npairs = n_pairs(tab.dim, tab.zero_L)
    max_re_T = float(np.max(mus.real) * tab.Ttau) if len(mus) else float("nan")
    out = {"route": "hill", "N": int(N), "K": K, "p": tab.p, "size": int(H.shape[0]),
           "weight_defect": float(ws.sum() - 2 * tab.d), "max_re_T": max_re_T}
    if not len(mus) or npairs * max_re_T > OVERFLOW_LOG:
        out.update({"coeffs": [float("nan")] * npairs, "rho": [], "margin": float("-inf"),
                    "verdict": "unstable", "overflow": True, "imag_defect": float("nan")})
    else:
        tr = [np.sum(ws * np.exp(k * mus * tab.Ttau)) for k in range(1, npairs + 1)]
        out["imag_defect"] = float(max(abs(t.imag) for t in tr))
        out.update(verdict_from_power_sums(tr, tab.dim, tab.zero_L, tab.theta, tol))
    if vectors:
        v = np.abs(vec[:, sel].reshape(2 * N + 1, 2 * tab.d, -1)) ** 2
        per_k = v.sum(axis=1)
        tot = per_k.sum(axis=0)
        ak = np.abs(np.arange(-N, N + 1))
        out["centroid"] = float(np.max((per_k * ak[:, None]).sum(axis=0) / tot))
        out["tail_weight"] = float(np.max(per_k[ak > 0.8 * N].sum(axis=0) / tot))
    return out


def index_change(a, b):
    """Scaled change of the characteristic coefficients between two results (inf on overflow
    mismatch, 0 when both overflow)."""
    if a.get("overflow") or b.get("overflow"):
        return 0.0 if (a.get("overflow") and b.get("overflow")) else float("inf")
    ca, cb = np.asarray(a["coeffs"]), np.asarray(b["coeffs"])
    return float(np.max(np.abs(ca - cb) / (1.0 + np.abs(cb))))


def floquet_hill_converged(tab: Table, K: int | None = None, N0: int | None = None, grow: float = 1.5,
                           ctol: float = 1e-7, N_max: int = 256, tol: float = 1e-6):
    """Raise N (x grow) until the characteristic coefficients change by less than ctol (scaled)
    between successive sizes. N is numerics: the rule looks only at the method's own output.
    Returns the result at the larger of the last two sizes, with 'dN' (the last change),
    'converged' and the list of sizes tried."""
    if N0 is None:
        N0 = max(16, 2 * (K or 0))
    N0 = min(N0, N_max)
    cap = tab.kmax // 2 if K is None else 10 ** 9
    prev, tried = floquet_hill(tab, min(N0, cap), K, tol), [min(N0, cap)]
    while True:
        N = min(int(math.ceil(tried[-1] * grow)), N_max, cap)
        if N <= tried[-1]:
            prev.update({"dN": float("nan"), "converged": False, "N_tried": tried})
            return prev
        cur = floquet_hill(tab, N, K, tol)
        tried.append(N)
        dN = index_change(prev, cur)
        if dN <= ctol or N >= min(N_max, cap):
            cur.update({"dN": dN, "converged": bool(dN <= ctol), "N_tried": tried})
            return cur
        prev = cur


# --------------------------------------------------------------------------------------------
# route 2: the exact Floquet problem of the K-truncated field (N -> infinity limit)
# --------------------------------------------------------------------------------------------

def _sym_pairs(d):
    return [(a, b) for a in range(d) for b in range(a, d)]


@functools.lru_cache(maxsize=None)
def _field_integrator(d: int, dim: int, Kc: int, tol: float = 1e-15):
    """Linear system dZ/dtau = A(tau) Z (Z a 2d x 2d matrix) for a trigonometric-polynomial field
    with harmonics up to Kc. Parameters: [Omega, w, then for k = 0..Kc: g_cos, g_sin,
    gG_cos (upper triangle), gG_sin (upper triangle)]."""
    n2 = 2 * d
    Z = [[hy.make_vars(f"z{i}_{j}") for j in range(n2)] for i in range(n2)]
    sp = _sym_pairs(d)
    per = 2 * (1 + len(sp))
    Om, w = hy.par[0], hy.par[1]
    g = hy.par[2]
    GG = {ab: hy.par[2 + 2 + i] for i, ab in enumerate(sp)}
    for k in range(1, Kc + 1):
        o = 2 + k * per
        c, s = hy.cos(float(k) * Om * hy.time), hy.sin(float(k) * Om * hy.time)
        g = g + hy.par[o] * c + hy.par[o + 1] * s
        for i, ab in enumerate(sp):
            GG[ab] = GG[ab] + hy.par[o + 2 + i] * c + hy.par[o + 2 + len(sp) + i] * s
    J = rotation_generator(dim, d // dim)
    sys = []
    for col in range(n2):
        for a in range(d):          # zeta' = g (pi - w J zeta)
            rhs = Z[d + a][col]
            for b in range(d):
                if J[a, b]:
                    rhs = rhs - w * float(J[a, b]) * Z[b][col]
            sys.append((Z[a][col], g * rhs))
        for a in range(d):          # pi' = (gG) zeta - g w J pi
            rhs = hy.expression(0.0)
            for b in range(d):
                rhs = rhs + GG[(min(a, b), max(a, b))] * Z[b][col]
            cor = hy.expression(0.0)
            for b in range(d):
                if J[a, b]:
                    cor = cor + float(J[a, b]) * Z[d + b][col]
            sys.append((Z[d + a][col], rhs - g * w * cor))
    order = [f"z{i}_{j}" for i in range(n2) for j in range(n2)]
    names = [str(lhs) for lhs, _ in sys]
    perm = [names.index(nm) for nm in order]
    ta = hy.taylor_adaptive(sys, [0.0] * (n2 * n2), pars=[0.0] * (2 + (Kc + 1) * per), tol=tol,
                            compact_mode=True)
    return ta, perm, per


_KC_LADDER = (4, 16, 64, 256)


def truncated_monodromy(tab: Table, K: int | None = None, nseg: int = 64, tol: float = 1e-15,
                        drop=(), early_exit: float = 2000.0):
    """Monodromy matrix of the K-truncated field by direct integration over one clock period, as
    a product of `nseg` segment matrices with running normalisation. Returns (Mhat, logscale):
    the monodromy matrix is exp(logscale) * Mhat. `drop` lists harmonics to zero as well.
    If the running log-norm passes `early_exit` (far above OVERFLOW_LOG) the integration stops
    and (None, inf) is returned: the result would be reported as an overflow in any case."""
    d = tab.d
    Kuse = tab.kmax if K is None else min(K, tab.kmax)
    Kc = next((k for k in _KC_LADDER if k >= Kuse), None)
    if Kc is None:
        raise ValueError(f"K = {Kuse} is beyond the compiled ladder {_KC_LADDER}")
    ta, perm, per = _field_integrator(d, tab.dim, Kc, tol)
    sp = _sym_pairs(d)
    pars = np.zeros(2 + (Kc + 1) * per)
    pars[0], pars[1] = tab.Omega, tab.w
    for k in range(0, Kuse + 1):
        if k in drop:
            continue
        g, gG = tab.coeff(k)
        f = 1.0 if k == 0 else 2.0
        o = 2 + k * per
        pars[o], pars[o + 1] = f * np.real(g), -f * np.imag(g)
        for i, (a, b) in enumerate(sp):
            pars[o + 2 + i] = f * gG[a, b].real
            pars[o + 2 + len(sp) + i] = -f * gG[a, b].imag
    ta.pars[:] = pars
    n2 = 2 * d
    eye = np.eye(n2)
    M, logscale = np.eye(n2), 0.0
    ta.time = 0.0
    init = np.empty(n2 * n2)
    init[perm] = eye.ravel()
    for s in range(nseg):
        ta.state[:] = init
        ta.propagate_until((s + 1) * tab.Ttau / nseg)
        Phi = np.asarray(ta.state)[perm].reshape(n2, n2)
        if not np.all(np.isfinite(Phi)):
            return None, float("inf")
        M = Phi @ M
        sc = np.max(np.abs(M))
        M /= sc
        logscale += math.log(sc)
        if logscale > early_exit:
            return None, float("inf")
    return M, logscale


def floquet_ode(tab: Table, K: int | None = None, tol: float = 1e-6, nseg: int = 64, drop=(),
                ode_tol: float = 1e-15):
    """Indices, margin and verdict of the exact Floquet problem of the K-truncated field."""
    npairs = n_pairs(tab.dim, tab.zero_L)
    Mh, ls = truncated_monodromy(tab, K, nseg, ode_tol, drop)
    out = {"route": "ode", "K": K, "p": tab.p, "log_norm": float(ls)}
    if Mh is None or npairs * ls > OVERFLOW_LOG:
        out.update({"coeffs": [float("nan")] * npairs, "rho": [], "margin": float("-inf"),
                    "verdict": "unstable", "overflow": True})
        return out
    M = Mh * math.exp(ls)
    tr, Mk = [], np.eye(M.shape[0])
    for _ in range(npairs):
        Mk = Mk @ M
        tr.append(np.trace(Mk))
    out.update(verdict_from_power_sums(tr, tab.dim, tab.zero_L, tab.theta, tol))
    return out


# --------------------------------------------------------------------------------------------
# one-call predictor
# --------------------------------------------------------------------------------------------

def predict(state0, masses, period, dim: int, theta: float = 0.0, K: int | None = None,
            N: int | None = None, p: float = 0.0, route: str = "hill", nsamples: int | None = None,
            frame_turns: int = 0, tol: float = 1e-6, tab: Table | None = None, vectors: bool = False):
    """Predict linear stability from the table truncated at K harmonics.

    route = 'hill': Hill's matrix. N given: that size, plus the change of the coefficients
            against ceil(1.5 N) as 'dN'. N None: sizes raised until converged
            (floquet_hill_converged).
    route = 'ode' : direct integration of the K-truncated field (no N)."""
    if tab is None:
        if nsamples is None:
            need = 8 * max(N or 0, K or 0, 32)
            nsamples = 1 << int(math.ceil(math.log2(max(1024, need))))
        tab = table(state0, masses, period, dim, theta, p, nsamples, frame_turns)
    if route == "ode":
        res = floquet_ode(tab, K, tol)
    elif N is None:
        res = floquet_hill_converged(tab, K, tol=tol)
    else:
        res = floquet_hill(tab, N, K, tol, vectors=vectors)
        N2 = int(math.ceil(1.5 * N))
        if (K is not None or 2 * N2 <= tab.kmax):
            res["dN"] = index_change(res, floquet_hill(tab, N2, K, tol))
    res["table"] = dict(tab.meta)
    return res


# --------------------------------------------------------------------------------------------
# the time-averaged field (K = 0)
# --------------------------------------------------------------------------------------------

def averaged_field(tab: Table):
    """Eigenvalues of the time-averaged tidal matrix (the k = 0 entry of the plain-time table,
    centre of mass removed; positive = repelling) and the exponents of the constant K = 0
    generator, which contains the frame terms. Scale-free forms use the period."""
    if tab.p != 0:
        raise ValueError("the time average is defined in plain time (p = 0)")
    G0 = tab.gG[0].real
    ev = np.sort(np.linalg.eigvalsh(0.5 * (G0 + G0.T)))
    mu = np.linalg.eigvals(tab.generator_block(0, 0))
    return {"G0_eigs": [float(x) for x in ev], "G0_trace": float(np.trace(G0)),
            "n_repelling": int(np.sum(ev > 1e-12 * np.max(np.abs(ev)))),
            "K0_max_re_T": float(np.max(mu.real) * tab.Ttau),
            "K0_exponents_T": [[float(m.real * tab.Ttau), float(m.imag * tab.Ttau)] for m in mu]}


# --------------------------------------------------------------------------------------------
# legacy interface (experiments 000 to 004): unweighted table in plain time, no frame, centre of
# mass kept, h used for both truncations. Kept unchanged so those scripts still run.
# --------------------------------------------------------------------------------------------

def tidal_matrix(q, masses, dim: int):
    """K(q) = d(acc)/d(q), shape (3*dim, 3*dim) (not mass-weighted)."""
    q = np.asarray(q, dtype=float).reshape(NB, dim)
    n = NB * dim
    K = np.zeros((n, n))
    eye = np.eye(dim)
    for i in range(NB):
        for j in range(NB):
            if i == j:
                continue
            d = q[j] - q[i]
            r = np.sqrt(d @ d)
            B = eye / r ** 3 - 3.0 * np.outer(d, d) / r ** 5
            K[dim * i:dim * i + dim, dim * j:dim * j + dim] += masses[j] * B
            K[dim * i:dim * i + dim, dim * i:dim * i + dim] -= masses[j] * B
    return K


def tidal_table(state0, masses, period, dim: int, nsamples: int = 2048):
    """Fourier table of K(t) over one period: array (nsamples, n, n) with coefficient k at index
    k mod nsamples. Also returns the sampled trajectory."""
    grid = np.arange(nsamples + 1) * period / nsamples
    traj = dyn.propagate(state0, masses, period, dim, grid=grid)[:nsamples]
    Kt = np.array([tidal_matrix(s[:NB * dim], masses, dim) for s in traj])
    return np.fft.fft(Kt, axis=0) / nsamples, traj


def hill_matrix(table, period, h: int):  # noqa: A002  (legacy argument name)
    """Hill's matrix truncated at |k| <= h, size 2n(2h+1)."""
    ns, n, _ = table.shape
    if 2 * h >= ns // 2:
        raise ValueError("not enough samples for this truncation")
    W = 2 * np.pi / period
    ks = np.arange(-h, h + 1)
    nb = len(ks)
    L = np.zeros((2 * n * nb, 2 * n * nb), dtype=complex)
    for a, k in enumerate(ks):
        o = 2 * n * a
        L[o:o + n, o + n:o + 2 * n] = np.eye(n)
        L[o:o + 2 * n, o:o + 2 * n] -= 1j * k * W * np.eye(2 * n)
        for b, kk in enumerate(ks):
            L[o + n:o + 2 * n, 2 * n * b:2 * n * b + n] += table[(k - kk) % ns]
    return L


def central_exponents(table, period, h: int):  # noqa: A002
    """The 2n eigenvalues of the truncated Hill matrix in the central strip |Im mu| <= W/2,
    choosing the 2n whose eigenvectors are most concentrated on low harmonics when the strip
    holds more than 2n."""
    ns, n, _ = table.shape
    W = 2 * np.pi / period
    mu, vec = np.linalg.eig(hill_matrix(table, period, h))
    nb = 2 * h + 1
    wts = np.abs(vec.reshape(nb, 2 * n, -1)) ** 2
    harm = np.abs(np.arange(-h, h + 1))[:, None, None]
    spread = (wts * harm).sum(axis=(0, 1)) / wts.sum(axis=(0, 1))
    idx = np.where(np.abs(mu.imag) <= W / 2 * (1 + 1e-9))[0]
    if len(idx) > 2 * n:
        idx = idx[np.argsort(spread[idx])[:2 * n]]
    return mu[idx], spread[idx]


def analyse(state0, masses, period, dim: int, h: int, nsamples: int | None = None, margin: float = 1e-6,
            table=None):  # noqa: A002
    """Legacy: predict linear stability from the unweighted plain-time table with one truncation h
    (inertial frame, truly periodic orbits only). New code should call `predict`."""
    if table is None:
        nsamples = nsamples or max(256, 8 * h)
        table, _ = tidal_table(state0, masses, period, dim, nsamples)
    mu, spread = central_exponents(table, period, h)
    n2 = 2 * NB * dim
    nt = stab.n_trivial(dim, is_zero_L(state0, masses, dim))
    npairs = (n2 - nt) // 2
    lam = np.exp(mu * period)
    p = [np.sum(lam ** k) - nt for k in range(1, npairs + 1)]
    rho, coeffs = stab.stability_indices_from_power_sums([complex(x) for x in p], npairs)
    verdict, typ = stab.classify(rho, margin)
    return {"h": h, "n_central": int(len(mu)), "rho": [[float(r.real), float(r.imag)] for r in rho],
            "verdict": verdict, "type": typ, "max_real_exponent": float(np.max(mu.real)),
            "max_spread": float(np.max(spread))}
