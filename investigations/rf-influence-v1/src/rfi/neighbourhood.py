"""Outcome O3: share of neighbours of a periodic orbit that look regular for N periods at distance rho.

Everything here is a finite-time, finite-sample measurement. The words used for a neighbour are
"regular for N periods" (both indicators below their thresholds, no escape, no close approach),
"chaotic" (an indicator above its threshold), "escape", "close" (close approach) and
"unreliable" (energy error above the stated bound).

Definitions (G = 1, state layout of rfi.dynamics: positions body by body, then velocities)
----------------------------------------------------------------------------------------
Orbit scales, averages over one period of the reference orbit in the centre-of-mass frame:
    ell^2 = < sum_i m_i |q_i|^2 > / M        (size)
    u^2   = < sum_i m_i |v_i|^2 > / M        (speed)
    d_min = smallest pair distance, r_max = largest pair distance.
Norm of a displacement (dq, dv) (the "scale-free norm"; invariant under the scaling
q -> s q, v -> s^-1/2 v, t -> s^3/2 t, and under a change of the mass unit):
    |d|^2 = sum_i (m_i / M) ( |dq_i|^2 / ell^2 + |dv_i|^2 / u^2 ).
Reduced normal space at a point x of the orbit: displacements that
  (1) keep the centre of mass and the total momentum (dim + dim linear conditions),
  (2) keep the energy and the angular momentum to first order (1 + 1 conditions in the plane,
      1 + 3 in space),
  (3) are orthogonal, in the norm above, to the symmetry directions at x that stay on that level:
      the flow, and the rotations that preserve the angular momentum (the one rotation in the
      plane; in space the rotation about L, or all three when L = 0).
Translations and boosts violate (1); the scaling direction and the family directions (change of
energy or of angular momentum) violate (2). Dimension: 4 in the plane, 6 in space with L != 0,
4 in space with L = 0, equal to the number of non-trivial Floquet multipliers.
A neighbour at distance rho: a base point x(t), t uniform in one period (or the catalogue
starting point), plus rho times a uniformly random unit vector of the reduced normal space at
x(t), then moved back onto the exact energy and angular-momentum level by a correction along the
gradients of the conserved quantities (which is orthogonal, in the norm, to the normal space and to
the symmetry directions; its size is O(rho^2)).

Indicators, per neighbour and per horizon N_h (prefixes of one run, so the horizon-N_h values are
those of a run of length N_h):
  * frequency drift: for each scale-free pair distance r_ij / ell sampled S times per period, the
    five leading spectral lines of the first half [0, N_h/2] are found by a Hann-windowed refined
    Fourier search with line subtraction (NAFF type) and the leading line is cleaned of the
    others; the same lines are then followed into the second half [N_h/2, N_h].
    drift = max over the three signals of |f_B - f_A| / f_A for the leading line.
  * MEGNO: time-averaged <Y>(N_h) from one tangent vector propagated with the first-order
    variational equations, started in the tangent space of the level set. <Y> -> 2 for linear
    growth of the tangent vector, <Y> ~ sigma t / 2 for exponential growth at rate sigma, and
    <Y> near 0 while the tangent vector only oscillates (close to a linearly stable orbit).
Stops, each reported apart from "chaotic":
  * close approach: a pair distance falls below close_factor (0.01) times the smallest pair
    distance d_min of the reference orbit (heyoka terminal event);
  * escape: the body outside the closest pair is farther than escape_factor (10) times r_max from
    the centre of mass of that pair, moving outwards, with positive two-body energy;
  * step limit: more than max_steps_factor (400) times the reference orbit's steps in one chunk.
Also recorded: the largest relative energy error at chunk ends, and the "shape excursion", the
largest distance of (r12, r13, r23) / ell from the closed curve that the reference orbit traces
in that space. A neighbour can look regular and still have moved far from the orbit (seen around
a circular Lagrange orbit just outside the Routh range); excursion / excursion of the first
period measures that.

Integration: heyoka adaptive Taylor method, double precision, tolerance 1e-18 (`prec` > 0
switches to heyoka multiprecision reals from the same double-precision initial state).

This module never computes a monodromy matrix, stability index, margin or verdict.
"""
from __future__ import annotations

import functools
import math
import time
import zlib

import heyoka as hy
import numpy as np

NB = 3
PAIRS = ((0, 1), (0, 2), (1, 2))

#: Default run configuration. Thresholds are NOT here; see `DEFAULT_THRESHOLDS`.
DEFAULT_CONFIG = {
    "n_periods": 2000,            # length of the run, in periods of the reference orbit
    "horizons": [500, 1000, 2000],  # horizons at which indicators are evaluated (prefixes)
    "samples_per_period": None,   # None: use the orbit's suggested value (prepare_orbit)
    "chunk_periods": 4,           # tangent vector renormalised, escape and energy checked per chunk
    "tol": 1e-18,                 # heyoka tolerance
    "prec": 0,                    # 0: double; else bits (heyoka real)
    "close_factor": 0.01,         # close approach: pair distance < close_factor * d_min(orbit)
    "escape_factor": 10.0,        # escape: body farther than escape_factor * r_max(orbit) ...
    "phase_mode": "uniform",      # base point: "uniform" in one period, or "start"
    "n_lines": 5,                 # spectral lines extracted per signal
    "n_clean": 2,                 # cleaning passes of the leading line
    "track_bins": 2.0,            # second-half search window around a first-half line (in bins)
    "base_seed": 20261224,
    "tangent_seed": 0,            # changes only the initial tangent vector
    "max_steps_factor": 400,      # step cap per chunk, in units of the orbit's steps per chunk
}

#: Thresholds frozen from the control runs of experiments/050_o3_dev (see its README).
DEFAULT_THRESHOLDS = {"drift": 1e-7, "megno": 3.0, "energy": 1e-9, "amplification": None}


# --------------------------------------------------------------------------------------------
# NAFF-type frequency analysis
# --------------------------------------------------------------------------------------------

def hann(m: int):
    """Hann weight of Laskar's chi_1, 1 + cos(pi s) on s in (-1, 1), sampled at cell centres.
    Mean 1."""
    n = np.arange(m)
    return 1.0 - np.cos(2.0 * np.pi * (n + 0.5) / m)


def _phi(xw, nc, f):
    """Windowed Fourier amplitude and its first two frequency derivatives.
    xw: signal times window / M; nc: centred sample index; f in cycles per sample."""
    e = np.exp((-2j * np.pi * f) * nc)
    b = xw * e
    p0 = b.sum()
    b = b * nc
    p1 = (-2j * np.pi) * b.sum()
    p2 = (-2j * np.pi) ** 2 * (b * nc).sum()
    return p0, p1, p2


def _padded_spectrum(res_w, pad=4):
    """|rfft| of an already windowed real series, zero-padded by at least `pad`."""
    nfft = 1 << int(math.ceil(math.log2(pad * len(res_w))))
    return np.abs(np.fft.rfft(res_w, nfft)), nfft


def _newton_peak(xw, nc, f, lo, hi, max_iter=60):
    """Safeguarded Newton iteration for a maximum of |phi(f)| inside the bracket [lo, hi]:
    root of g(f) = Re(conj(phi) dphi/df) with g > 0 to the left of the maximum."""
    for _ in range(max_iter):
        p0, p1, p2 = _phi(xw, nc, f)
        g = (np.conj(p0) * p1).real
        dg = (np.conj(p1) * p1).real + (np.conj(p0) * p2).real
        if g == 0.0:
            break
        if g > 0:
            lo = f
        else:
            hi = f
        step = -g / dg if dg < 0 else None
        if step is not None and abs(step) <= 1e-14 * abs(f):
            f = f + step
            break
        fn = f + step if step is not None else f
        if step is None or not (lo < fn < hi):
            fn = 0.5 * (lo + hi)
            if hi - lo <= 1e-14 * abs(f):
                f = fn
                break
        f = fn
    return float(f)


def refine_frequency(x, f0=None, half_width=None, pad=4):
    """Local maximum of the Hann-windowed spectrum |phi(f)| of the real series x.

    f0 None: global maximum over 0 < f < 1/2 (the main lobe of f = 0 excluded). Otherwise the
    largest maximum within [f0 - half_width, f0 + half_width] (cycles per sample). A coarse peak
    is taken from a zero-padded FFT and refined by safeguarded Newton iteration on
    Re(conj(phi) dphi/df) = 0. Returns (f, |phi|, ok); ok is False when the coarse maximum sits
    on the edge of the search window (no interior maximum found there)."""
    x = np.asarray(x, dtype=float)
    m = len(x)
    xw = x * hann(m) / m
    sp, nfft = _padded_spectrum(xw, pad)
    if f0 is None:
        k_lo, k_hi = max(1, int(round(0.75 * nfft / m))), len(sp) - 2
    else:
        k_lo = max(1, int(math.floor((f0 - half_width) * nfft)))
        k_hi = min(len(sp) - 2, int(math.ceil((f0 + half_width) * nfft)))
    k = k_lo + int(np.argmax(sp[k_lo:k_hi + 1]))
    ok = bool(sp[k] >= sp[k - 1] and sp[k] >= sp[k + 1])
    nc = np.arange(m) - 0.5 * (m - 1)
    f = _newton_peak(xw, nc, k / nfft, (k - 1) / nfft, (k + 1) / nfft)
    return f, float(abs(_phi(xw, nc, f)[0])), ok


def _solve_lines(cols, w, x):
    """Hann-weighted least squares for the coefficients of the columns (constant, then a cosine
    and a sine per line). Returns (coefficients, fitted series)."""
    a = np.column_stack(cols)
    aw = a * w[:, None]
    coef = np.linalg.lstsq(aw.T @ a, aw.T @ x, rcond=None)[0]
    return coef, a @ coef


def naff(x, n_lines=5, guesses=None, track_bins=2.0, n_clean=2):
    """NAFF-type analysis of a real, uniformly sampled series.

    Line by line: maximum of the Hann-windowed spectrum of the current residual, refined by
    Newton iteration; then all lines found so far (and a constant) are refitted by Hann-weighted
    least squares and subtracted. With `guesses` (frequencies in cycles per sample), line k is
    searched only within `track_bins` bins (1 bin = 1/len(x)) of guesses[k] instead of globally.
    Cleaning: after each new line (and `n_clean` more times at the end) the frequency of the first
    (leading) line is refined again on the series from which the fit of all the other lines has
    been subtracted. This removes the bias that neighbouring lines put on the first estimate, as
    far as those lines are among the `n_lines` extracted; n_clean = 0 switches all cleaning off.
    Returns a dict with lists `freq` (cycles per sample, positive), `amp` (amplitude of the real
    line), `ok` (False: no interior maximum in the search window).
    """
    x = np.asarray(x, dtype=float)
    m = len(x)
    w = hann(m)
    nc = np.arange(m) - 0.5 * (m - 1)
    res = x - np.sum(x * w) / np.sum(w)
    freqs, oks = [], []
    cols = [np.ones(m)]
    coef = np.zeros(1)

    def line_cols(f):
        ph = (2 * np.pi * f) * nc
        return [np.cos(ph), np.sin(ph)]

    def clean_leading(res, coef):
        own = coef[1] * cols[1] + coef[2] * cols[2]
        f = abs(_newton_peak((res + own) * w / m, nc, freqs[0], freqs[0] - 0.5 / m, freqs[0] + 0.5 / m))
        if f == freqs[0]:
            return res, coef, False
        freqs[0] = f
        cols[1:3] = line_cols(f)
        coef, fit = _solve_lines(cols, w, x)
        return x - fit, coef, True

    for k in range(n_lines):
        if guesses is None:
            f, _, ok = refine_frequency(res)
        else:
            f, _, ok = refine_frequency(res, float(guesses[k]), track_bins / m)
        freqs.append(abs(f))
        oks.append(ok)
        cols += line_cols(freqs[-1])
        coef, fit = _solve_lines(cols, w, x)
        res = x - fit
        if k > 0 and n_clean > 0:
            res, coef, _ = clean_leading(res, coef)
    if n_lines > 1:
        for _ in range(n_clean):
            res, coef, changed = clean_leading(res, coef)
            if not changed:
                break
    amps = [float(math.hypot(coef[1 + 2 * i], coef[2 + 2 * i])) for i in range(n_lines)]
    return {"freq": [float(f) for f in freqs], "amp": amps, "ok": oks}


def frequency_drift(x, n_lines=5, track_bins=2.0, n_clean=2):
    """Lines of the first half of x, followed into the second half.
    Returns dict: fa, fb (cycles per sample), aa, ab (amplitudes), ok (per line)."""
    x = np.asarray(x, dtype=float)
    m = len(x) // 2
    a = naff(x[:m], n_lines, n_clean=n_clean)
    b = naff(x[m:2 * m], n_lines, guesses=a["freq"], track_bins=track_bins, n_clean=n_clean)
    return {"fa": a["freq"], "fb": b["freq"], "aa": a["amp"], "ab": b["amp"],
            "ok": [bool(p and q) for p, q in zip(a["ok"], b["ok"])]}


# --------------------------------------------------------------------------------------------
# MEGNO from a sampled log-norm of the tangent vector
# --------------------------------------------------------------------------------------------

def megno_from_lognorm(lam, dt=1.0):
    """MEGNO from samples lam[n] = ln(|delta(t_n)| / |delta(0)|), t_n = n dt.

    Y(t) = (2/t) int_0^t s (dlam/ds) ds = 2 lam(t) - (2/t) int_0^t lam ds   (by parts),
    <Y>(t) = (1/t) int_0^t Y ds. Both by the trapezoid rule. Returns (Y, <Y>) as arrays over
    the samples (entry 0 is 0)."""
    lam = np.asarray(lam, dtype=float)
    n = len(lam)
    t = dt * np.arange(n)
    i1 = np.concatenate([[0.0], np.cumsum(0.5 * (lam[1:] + lam[:-1]) * dt)])
    y = np.zeros(n)
    y[1:] = 2.0 * lam[1:] - 2.0 * i1[1:] / t[1:]
    i2 = np.concatenate([[0.0], np.cumsum(0.5 * (y[1:] + y[:-1]) * dt)])
    ybar = np.zeros(n)
    ybar[1:] = i2[1:] / t[1:]
    return y, ybar


# --------------------------------------------------------------------------------------------
# Geometry: conserved quantities, symmetry directions, norm, reduced normal space
# --------------------------------------------------------------------------------------------

def _split(x, dim):
    x = np.asarray(x, dtype=float)
    return x[:NB * dim].reshape(NB, dim), x[NB * dim:].reshape(NB, dim)


def accelerations(q, masses):
    a = np.zeros_like(q)
    for i, j in PAIRS:
        d = q[j] - q[i]
        r3 = np.dot(d, d) ** 1.5
        a[i] += masses[j] * d / r3
        a[j] -= masses[i] * d / r3
    return a


def energy(x, masses, dim):
    q, v = _split(x, dim)
    m = np.asarray(masses, dtype=float)
    pot = -sum(m[i] * m[j] / np.linalg.norm(q[i] - q[j]) for i, j in PAIRS)
    return float(0.5 * np.sum(m[:, None] * v * v) + pot)


def angular_momentum(x, masses, dim):
    """Length 1 (plane) or 3 (space)."""
    q, v = _split(x, dim)
    m = np.asarray(masses, dtype=float)
    if dim == 2:
        return np.array([float(np.sum(m * (q[:, 0] * v[:, 1] - q[:, 1] * v[:, 0])))])
    return np.sum(m[:, None] * np.cross(q, v), axis=0)


def to_com_frame(x, masses, dim):
    q, v = _split(x, dim)
    m = np.asarray(masses, dtype=float)
    qc = (m[:, None] * q).sum(0) / m.sum()
    vc = (m[:, None] * v).sum(0) / m.sum()
    return np.concatenate([(q - qc).ravel(), (v - vc).ravel()]), float(np.max(np.abs(qc))), float(np.max(np.abs(vc)))


def conserved(x, masses, dim):
    """Vector of conserved quantities: centre of mass (dim), mean velocity (dim), energy, L."""
    q, v = _split(x, dim)
    m = np.asarray(masses, dtype=float)
    mt = m.sum()
    return np.concatenate([(m[:, None] * q).sum(0) / mt, (m[:, None] * v).sum(0) / mt,
                           [energy(x, masses, dim)], angular_momentum(x, masses, dim)])


def conserved_gradients(x, masses, dim):
    """Rows: gradients of `conserved` with respect to the state."""
    q, v = _split(x, dim)
    m = np.asarray(masses, dtype=float)
    mt = m.sum()
    n = NB * dim
    rows = []
    for c in range(dim):
        g = np.zeros(2 * n)
        g[c:n:dim] = m / mt
        rows.append(g)
    for c in range(dim):
        g = np.zeros(2 * n)
        g[n + c::dim] = m / mt
        rows.append(g)
    a = accelerations(q, m)
    rows.append(np.concatenate([(-m[:, None] * a).ravel(), (m[:, None] * v).ravel()]))
    if dim == 2:
        gq = np.column_stack([m * v[:, 1], -m * v[:, 0]])
        gv = np.column_stack([-m * q[:, 1], m * q[:, 0]])
        rows.append(np.concatenate([gq.ravel(), gv.ravel()]))
    else:
        for k in range(3):
            e = np.zeros(3)
            e[k] = 1.0
            # L_k = sum m e.(q x v):  dL_k/dq = m (v x e),  dL_k/dv = m (e x q)
            gq = m[:, None] * np.cross(v, e)
            gv = m[:, None] * np.cross(e, q)
            rows.append(np.concatenate([gq.ravel(), gv.ravel()]))
    return np.array(rows)


def symmetry_directions(x, masses, dim, zero_l_tol=1e-9):
    """Rows: tangent vectors at x of the symmetries that stay on the energy and angular-momentum
    level: the flow, and the rotations that preserve L."""
    q, v = _split(x, dim)
    m = np.asarray(masses, dtype=float)
    rows = [np.concatenate([v.ravel(), accelerations(q, m).ravel()])]
    if dim == 2:
        rot = lambda a: np.column_stack([-a[:, 1], a[:, 0]])  # noqa: E731
        rows.append(np.concatenate([rot(q).ravel(), rot(v).ravel()]))
    else:
        lvec = angular_momentum(x, m, dim)
        scale = np.sum(m) * max(1e-300, np.sqrt(np.sum(q * q) * np.sum(v * v)))
        if np.linalg.norm(lvec) > zero_l_tol * scale:
            axes = [lvec / np.linalg.norm(lvec)]
        else:
            axes = list(np.eye(3))
        for e in axes:
            rows.append(np.concatenate([np.cross(e, q).ravel(), np.cross(e, v).ravel()]))
    return np.array(rows)


def metric_diagonal(masses, dim, ell, u):
    """Diagonal of the metric G of the scale-free norm: |d|^2 = d^T G d."""
    m = np.asarray(masses, dtype=float)
    w = np.repeat(m / m.sum(), dim)
    return np.concatenate([w / ell ** 2, w / u ** 2])


def norm(d, gdiag):
    return float(np.sqrt(np.sum(gdiag * np.asarray(d, dtype=float) ** 2)))


def normal_basis(x, masses, dim, ell, u):
    """Columns: basis of the reduced normal space at x, orthonormal in the scale-free norm."""
    g = metric_diagonal(masses, dim, ell, u)
    sg = np.sqrt(g)
    c = conserved_gradients(x, masses, dim) / sg[None, :]
    s = symmetry_directions(x, masses, dim) * sg[None, :]
    a = np.vstack([c, s])
    a = a / np.linalg.norm(a, axis=1)[:, None]
    _, sv, vt = np.linalg.svd(a)
    rank = int(np.sum(sv > 1e-9 * sv[0]))
    return (vt[rank:].T) / sg[:, None]


def tangent_projection(d, x, masses, dim, ell, u):
    """Orthogonal projection (in the norm) of d onto the tangent space of the level set at x."""
    g = metric_diagonal(masses, dim, ell, u)
    sg = np.sqrt(g)
    c = conserved_gradients(x, masses, dim) / sg[None, :]
    y = np.asarray(d, dtype=float) * sg
    coef, *_ = np.linalg.lstsq(c.T, y, rcond=None)
    return (y - c.T @ coef) / sg


def project_to_level(x, target, masses, dim, ell, u, max_iter=30):
    """Move x onto the level set conserved(x) = target by Gauss-Newton steps of smallest norm
    (each step lies in the span of G^-1 grad C at the current point). Returns (x, residual), the
    residual being the largest |C - target| in natural units (ell, u, M u^2, M ell u)."""
    g = metric_diagonal(masses, dim, ell, u)
    mt = float(np.sum(masses))
    scale = np.array([ell] * dim + [u] * dim + [mt * u * u] + [mt * ell * u] * (len(target) - 2 * dim - 1))
    x = np.array(x, dtype=float)
    res = np.inf
    for _ in range(max_iter):
        r = (conserved(x, masses, dim) - target) / scale
        res = float(np.max(np.abs(r)))
        if res < 1e-15:
            break
        dirs = (conserved_gradients(x, masses, dim) / g[None, :]).T        # columns G^-1 grad C_k
        jac = (conserved_gradients(x, masses, dim) @ dirs) / scale[:, None]
        a, *_ = np.linalg.lstsq(jac, -r, rcond=1e-13)
        x = x + dirs @ a
    return x, res


def remove_symmetry_component(d, x, masses, dim, ell, u):
    """Orthogonal projection (in the norm) of d onto the complement of the symmetry directions at x."""
    g = metric_diagonal(masses, dim, ell, u)
    sg = np.sqrt(g)
    s = (symmetry_directions(x, masses, dim) * sg[None, :]).T
    y = np.asarray(d, dtype=float) * sg
    coef, *_ = np.linalg.lstsq(s, y, rcond=1e-9)
    return (y - s @ coef) / sg


# --------------------------------------------------------------------------------------------
# Integrator: flow plus one tangent vector, with close-approach events
# --------------------------------------------------------------------------------------------

@functools.lru_cache(maxsize=None)
def tangent_integrator(dim: int, tol: float = 1e-18, prec: int = 0):
    """heyoka integrator for (q, v, dq, dv): three bodies plus one tangent vector (first-order
    variational equations). Parameters: par[0..2] masses, par[3] squared close-approach distance.
    Terminal events: pair distance falling through sqrt(par[3]) (event index = pair index)."""
    n = NB * dim
    q = hy.make_vars(*[f"q{i}" for i in range(n)])
    v = hy.make_vars(*[f"v{i}" for i in range(n)])
    dq = hy.make_vars(*[f"dq{i}" for i in range(n)])
    dv = hy.make_vars(*[f"dv{i}" for i in range(n)])
    acc = [hy.expression(0.0)] * n
    dacc = [hy.expression(0.0)] * n
    r2s = []
    for i, j in PAIRS:
        d = [q[dim * j + c] - q[dim * i + c] for c in range(dim)]
        dd = [dq[dim * j + c] - dq[dim * i + c] for c in range(dim)]
        r2 = hy.sum([d[c] * d[c] for c in range(dim)])
        ddot = hy.sum([d[c] * dd[c] for c in range(dim)])
        r3 = r2 ** -1.5
        r5 = r2 ** -2.5
        r2s.append(r2)
        for c in range(dim):
            f = d[c] * r3
            df = dd[c] * r3 - 3.0 * d[c] * ddot * r5
            acc[dim * i + c] = acc[dim * i + c] + hy.par[j] * f
            acc[dim * j + c] = acc[dim * j + c] - hy.par[i] * f
            dacc[dim * i + c] = dacc[dim * i + c] + hy.par[j] * df
            dacc[dim * j + c] = dacc[dim * j + c] - hy.par[i] * df
    sys = ([(q[i], v[i]) for i in range(n)] + [(v[i], acc[i]) for i in range(n)]
           + [(dq[i], dv[i]) for i in range(n)] + [(dv[i], dacc[i]) for i in range(n)])
    evs = [hy.t_event(r2 - hy.par[3], direction=hy.event_direction.negative,
                      **({"fp_type": hy.real} if prec else {})) for r2 in r2s]
    if prec:
        z = hy.real(0, prec)
        return hy.taylor_adaptive(sys, [z] * (4 * n), pars=[hy.real(1, prec)] * 3 + [z], fp_type=hy.real,
                                  prec=prec, tol=hy.real(tol, prec), t_events=evs, compact_mode=True)
    return hy.taylor_adaptive(sys, [0.0] * (4 * n), pars=[1.0, 1.0, 1.0, 0.0], tol=tol, t_events=evs,
                              compact_mode=True)


def _set(ta, masses, d_close, x, delta, prec):
    n2 = len(x)
    if prec:
        r = lambda a: hy.real(float(a), prec)  # noqa: E731
        ta.time = r(0.0)
        ta.pars[:] = [r(m) for m in masses] + [r(d_close ** 2)]
        ta.state[:] = [r(a) for a in x] + [r(a) for a in delta]
    else:
        ta.time = 0.0
        ta.pars[:3] = masses
        ta.pars[3] = d_close ** 2
        ta.state[:n2] = x
        ta.state[n2:] = delta


def _grid(ta, grid, prec, max_steps=0):
    """propagate_grid from time 0. Returns (terminal event index or None, steps, array as float,
    hit the step limit)."""
    if prec:
        ta.time = hy.real(0.0, prec)
        g = np.array([hy.real(float(a), prec) for a in grid])
    else:
        ta.time = 0.0
        g = np.asarray(grid, dtype=float)
    res = ta.propagate_grid(g, max_steps=max_steps) if max_steps else ta.propagate_grid(g)
    oc = res[0]
    arr = np.asarray(res[-1])
    if prec:
        arr = arr.astype(float)
    ev = None
    limit = False
    if oc == hy.taylor_outcome.step_limit:
        limit = True
    elif oc != hy.taylor_outcome.time_limit and oc != hy.taylor_outcome.success:
        ev = -int(oc) - 1
    return ev, int(res[3]), arr, limit


# --------------------------------------------------------------------------------------------
# Reference orbit preparation
# --------------------------------------------------------------------------------------------

def pair_distances(q):
    """q: (..., NB, dim) -> (..., 3)."""
    return np.stack([np.linalg.norm(q[..., j, :] - q[..., i, :], axis=-1) for i, j in PAIRS], axis=-1)


def prepare_orbit(rec, n_grid=4096, tol=1e-18):
    """Scales and bookkeeping of a reference orbit. `rec` is a catalogue record (keys id, dim,
    masses, q0, v0, period, relative_rotation). Returns a JSON-serialisable dict used by every
    other function here. No stability quantity is computed."""
    dim = int(rec["dim"])
    masses = [float(m) for m in rec["masses"]]
    x0 = np.concatenate([np.asarray(rec["q0"], dtype=float).ravel(), np.asarray(rec["v0"], dtype=float).ravel()])
    x0, qshift, vshift = to_com_frame(x0, masses, dim)
    period = float(rec["period"])
    theta = float(rec.get("relative_rotation", 0.0) or 0.0)
    n = NB * dim
    ta = tangent_integrator(dim, tol, 0)
    _set(ta, masses, 0.0, x0, np.zeros(2 * n), 0)
    t0 = time.process_time()
    _, steps, arr, _ = _grid(ta, period * np.arange(n_grid + 1) / n_grid, 0)
    cpu = time.process_time() - t0
    m = np.asarray(masses)
    q = arr[:, :n].reshape(-1, NB, dim)
    v = arr[:, n:2 * n].reshape(-1, NB, dim)
    ell = float(np.sqrt(np.mean(np.sum(m[None, :, None] * q[:-1] ** 2, axis=(1, 2))) / m.sum()))
    u = float(np.sqrt(np.mean(np.sum(m[None, :, None] * v[:-1] ** 2, axis=(1, 2))) / m.sum()))
    r = pair_distances(q)
    # closure, up to the relative rotation, of the pair distances and of the state
    xt = arr[-1, :2 * n]
    if theta:
        c, s = math.cos(-theta), math.sin(-theta)
        blk = np.eye(dim)
        blk[0, 0], blk[0, 1], blk[1, 0], blk[1, 1] = c, -s, s, c
        xt = np.kron(np.eye(2 * NB), blk) @ xt
    closure = float(np.max(np.abs(xt - x0)))
    # harmonic content of the pair distances -> sampling rate
    rigid = bool(np.max(r[:-1].std(0) / r[:-1].mean(0)) < 1e-9)    # relative equilibrium
    if rigid:
        k_lead = k_tail = 1
    else:
        sp = np.abs(np.fft.rfft(r[:-1] - r[:-1].mean(0), axis=0)) ** 2
        k_lead = int(max(np.argmax(sp[:, j]) for j in range(3)))
        cum = np.cumsum(sp.sum(1)) / max(sp.sum(), 1e-300)
        k_tail = int(np.searchsorted(cum, 0.99))
    s_sugg = 1 << int(math.ceil(math.log2(max(32, 4 * k_tail, 8 * k_lead))))
    s_sugg = int(min(s_sugg, 512))
    e0 = energy(x0, masses, dim)
    return {
        "id": rec["id"], "dim": dim, "masses": masses, "state0": [float(a) for a in x0], "period": period,
        "relative_rotation": theta, "ell": ell, "u": u, "d_min": float(r.min()), "r_max": float(r.max()),
        "energy": e0, "angular_momentum": [float(a) for a in angular_momentum(x0, masses, dim)],
        "scale_free_period": float(period * abs(e0) ** 1.5 / m.sum() ** 2.5),
        "closure": closure, "com_shift": [qshift, vshift], "steps_per_period": steps, "rigid": rigid,
        "cpu_per_period": cpu, "k_lead": k_lead, "k_tail": k_tail, "samples_per_period": s_sugg,
    }


_CURVES = {}


def reference_shape_curve(orb, n=4096):
    """Closed curve traced by the scaled pair distances (r12, r13, r23) / ell of the reference
    orbit over one period, as an (n, 3) array. Cached per process."""
    key = (orb["id"], orb["period"], n)
    if key not in _CURVES:
        dim = orb["dim"]
        nn = NB * dim
        ta = tangent_integrator(dim, 1e-18, 0)
        _set(ta, orb["masses"], 0.0, np.asarray(orb["state0"]), np.zeros(2 * nn), 0)
        _, _, arr, _ = _grid(ta, orb["period"] * np.arange(n) / n, 0)
        _CURVES[key] = pair_distances(arr[:, :nn].reshape(-1, NB, dim)) / orb["ell"]
    return _CURVES[key]


def shape_excursion(shape, curve):
    """Distance of each point of `shape` (m, 3) from the closed polyline `curve` (n, 3)."""
    from scipy.spatial import cKDTree
    n = len(curve)
    _, i = cKDTree(curve).query(shape)
    best = np.full(len(shape), np.inf)
    for a, b in ((i - 1) % n, i), (i, (i + 1) % n):
        p, e = curve[a], curve[b] - curve[a]
        ee = np.sum(e * e, axis=1)
        t = np.clip(np.sum((shape - p) * e, axis=1) / np.where(ee > 0, ee, 1.0), 0.0, 1.0)
        best = np.minimum(best, np.linalg.norm(shape - p - t[:, None] * e, axis=1))
    return best


# --------------------------------------------------------------------------------------------
# Sampling of neighbours
# --------------------------------------------------------------------------------------------

def _rng(base_seed, orbit_id, *ints):
    return np.random.default_rng(np.random.SeedSequence([int(base_seed), zlib.crc32(str(orbit_id).encode())]
                                                        + [int(i) for i in ints]))


def base_point(orb, phase, tol=1e-18):
    """State of the reference orbit at time phase * period (phase in [0, 1))."""
    x0 = np.asarray(orb["state0"], dtype=float)
    if phase == 0.0:
        return x0
    dim = orb["dim"]
    ta = tangent_integrator(dim, tol, 0)
    _set(ta, orb["masses"], 0.0, x0, np.zeros(len(x0)), 0)
    ta.propagate_until(float(phase) * orb["period"])
    return ta.state[:len(x0)].copy()


def sample_neighbour(orb, rho, rho_index, k, base_seed=DEFAULT_CONFIG["base_seed"], phase_mode="uniform"):
    """Neighbour number k of the orbit at distance rho. Deterministic in (base_seed, orbit id,
    rho_index, k). Returns (state, info).

    The draw: base point x_b = x(phase * T); direction uniform on the unit sphere of the reduced
    normal space at x_b; displacement rho * direction; then alternately (i) moved onto the exact
    level set, (ii) made orthogonal to the symmetry directions at x_b and rescaled to norm rho,
    until both hold. For an orbit on which the energy and angular-momentum gradients are
    independent, step (i) is an O(rho^2) correction. At a relative equilibrium (circular Lagrange
    or Euler) the two gradients are parallel on the orbit, the reduced normal space has dimension
    6 instead of 4, the level set is a cone in it, and step (i) is an O(rho) projection onto that
    cone; the draw is then not uniform on the cone."""
    dim, masses, ell, u = orb["dim"], orb["masses"], orb["ell"], orb["u"]
    rng = _rng(base_seed, orb["id"], rho_index, k)
    phase = float(rng.random()) if phase_mode == "uniform" else 0.0
    xi_all = rng.standard_normal(16)
    xb = base_point(orb, phase)
    basis = normal_basis(xb, masses, dim, ell, u)
    nd = basis.shape[1]
    xi = xi_all[:nd] / np.linalg.norm(xi_all[:nd])
    target = conserved(xb, masses, dim)
    g = metric_diagonal(masses, dim, ell, u)
    d = rho * (basis @ xi)
    d_lin = d.copy()
    res, iters = np.inf, 0
    for iters in range(1, 301):
        x, _ = project_to_level(xb + d, target, masses, dim, ell, u)
        d = remove_symmetry_component(x - xb, xb, masses, dim, ell, u)
        d = d * (rho / norm(d, g))
        _, res = project_to_level(xb + d, target, masses, dim, ell, u, max_iter=1)
        if res < 1e-14:
            break
    x = xb + d
    sym = symmetry_directions(xb, masses, dim)
    info = {
        "phase": phase, "normal_dim": int(nd), "norm": norm(d, g), "level_residual": res,
        "level_iterations": iters, "level_shift": norm(d - d_lin, g) / rho,
        "sym_overlap": float(max(abs(np.sum(g * d * s_)) / (norm(s_, g) * norm(d, g)) for s_ in sym)),
    }
    return x, info


# --------------------------------------------------------------------------------------------
# One neighbour: integrate, detect escape and close approach, compute indicators
# --------------------------------------------------------------------------------------------

def _escape_time_index(arr, masses, dim, r_esc):
    """First grid index at which the body that is not in the closest pair is farther than r_esc
    from the centre of mass of that pair, moving outwards, with positive two-body energy relative
    to the pair (1/2 V^2 - M / R > 0, M the total mass). -1 if none."""
    n = NB * dim
    m = np.asarray(masses, dtype=float)
    q = arr[:, :n].reshape(-1, NB, dim)
    v = arr[:, n:2 * n].reshape(-1, NB, dim)
    third = 2 - np.argmin(pair_distances(q), axis=1)      # pairs (0,1), (0,2), (1,2) -> body 2, 1, 0
    first = -1
    for i in range(NB):
        j, k = [b for b in range(NB) if b != i]
        mjk = m[j] + m[k]
        rr = q[:, i] - (m[j] * q[:, j] + m[k] * q[:, k]) / mjk
        vv = v[:, i] - (m[j] * v[:, j] + m[k] * v[:, k]) / mjk
        dist = np.linalg.norm(rr, axis=1)
        e2 = 0.5 * np.sum(vv * vv, axis=1) - m.sum() / dist
        hit = np.nonzero((third == i) & (dist > r_esc) & (e2 > 0) & (np.sum(rr * vv, axis=1) > 0))[0]
        if len(hit) and (first < 0 or hit[0] < first):
            first = int(hit[0])
    return first


def run_state(orb, x, cfg=None, tangent=None):
    """Integrate one initial state near the orbit and compute the indicators. Returns a dict."""
    c = dict(DEFAULT_CONFIG)
    c.update(cfg or {})
    dim, masses, period = orb["dim"], orb["masses"], orb["period"]
    ell, u = orb["ell"], orb["u"]
    n = NB * dim
    s = int(c["samples_per_period"] or orb["samples_per_period"])
    npd, chunk = int(c["n_periods"]), int(c["chunk_periods"])
    prec = int(c["prec"])
    g = metric_diagonal(masses, dim, ell, u)
    d_close = c["close_factor"] * orb["d_min"]
    r_esc = c["escape_factor"] * orb["r_max"]
    x = np.asarray(x, dtype=float)
    if tangent is None:
        rng = _rng(c["base_seed"], orb["id"], 987654321, int(c["tangent_seed"]),
                   zlib.crc32(np.asarray(x).tobytes()))
        tangent = rng.standard_normal(2 * n) / np.sqrt(g)
    tangent = tangent_projection(tangent, x, masses, dim, ell, u)
    tangent = tangent / norm(tangent, g)
    e0 = energy(x, masses, dim)
    l0 = angular_momentum(x, masses, dim)
    ta = tangent_integrator(dim, float(c["tol"]), prec)
    _set(ta, masses, d_close, x, tangent, prec)
    grid = period * np.arange(chunk * s + 1) / s
    max_steps = int(c["max_steps_factor"] * max(1, orb["steps_per_period"]) * chunk)
    rs, lams = [], []
    logacc = 0.0
    status, t_end, ev_pair = "completed", float(npd), None
    e_err = l_err = 0.0
    e_hist = []
    steps = 0
    r_lo, r_hi = np.inf, 0.0
    t_cpu = time.process_time()
    for ic in range(int(math.ceil(npd / chunk))):
        ev, st, arr, limit = _grid(ta, grid, prec, max_steps)
        steps += st
        if len(arr) == 0:
            status, t_end = "fail", ic * chunk
            break
        r = pair_distances(arr[:, :n].reshape(-1, NB, dim))
        lam = logacc + 0.5 * np.log(np.sum(g[None, :] * arr[:, 2 * n:] ** 2, axis=1))
        iesc = _escape_time_index(arr, masses, dim, r_esc)
        r_lo, r_hi = min(r_lo, float(r.min())), max(r_hi, float(r.max()))
        complete = ev is None and not limit and len(arr) == len(grid)
        if iesc >= 0:
            status, t_end = "escape", ic * chunk + iesc / s
            rs.append(r[:iesc])
            lams.append(lam[:iesc])
            break
        if not complete:
            status = "close" if ev is not None else ("steplimit" if limit else "fail")
            ev_pair = ev
            if ev is not None:
                r_lo = min(r_lo, d_close)
            t_end = ic * chunk + float(ta.time) / period
            rs.append(r)
            lams.append(lam)
            break
        rs.append(r[:-1])
        lams.append(lam[:-1])
        xe = np.array([float(a) for a in ta.state[:2 * n]])
        e_err = max(e_err, abs(energy(xe, masses, dim) - e0) / abs(e0))
        e_hist.append(e_err)
        l_err = max(l_err, float(np.max(np.abs(angular_momentum(xe, masses, dim) - l0))))
        de = np.array([float(a) for a in ta.state[2 * n:]])
        nrm = norm(de, g)
        logacc += math.log(nrm)
        if prec:
            ta.state[2 * n:] = [hy.real(float(a) / nrm, prec) for a in de]
        else:
            ta.state[2 * n:] = de / nrm
    cpu_int = time.process_time() - t_cpu
    rs = np.concatenate(rs) if rs else np.zeros((0, 3))
    lams = np.concatenate(lams) if lams else np.zeros(0)
    t_cpu = time.process_time()
    hz = {}
    _, ybar = megno_from_lognorm(lams, 1.0 / s) if len(lams) > 1 else (None, np.zeros(1))
    stride = max(1, s // 16)
    exc = (np.maximum.accumulate(shape_excursion(rs[::stride] / ell, reference_shape_curve(orb)))
           if len(rs) else np.zeros(1))
    for nh in c["horizons"]:
        nh = int(nh)
        if nh > npd:
            continue
        m = nh * s
        if len(rs) < m:
            hz[str(nh)] = {"alive": False}
            continue
        out = {"alive": True, "megno": float(ybar[m - 1]), "lnd": float(lams[m - 1]),
               "megno_half": float(ybar[m // 2 - 1]), "excursion": float(exc[(m - 1) // stride]),
               "energy_err": float(e_hist[min(len(e_hist), int(math.ceil(nh / chunk))) - 1]) if e_hist else 0.0}
        fa, fb, aa, ab, ok = [], [], [], [], []
        for j in range(3):
            fd = frequency_drift(rs[:m, j] / ell, int(c["n_lines"]), float(c["track_bins"]), int(c["n_clean"]))
            fa.append([f * s for f in fd["fa"]])       # cycles per period
            fb.append([f * s for f in fd["fb"]])
            aa.append(fd["aa"])
            ab.append(fd["ab"])
            ok.append(fd["ok"])
        out.update({"fa": fa, "fb": fb, "aa": aa, "ab": ab, "ok": ok})
        # a leading "line" at zero frequency means the signal is dominated by a trend, not by an
        # oscillation: recorded as a relative drift of 1
        out["drift"] = float(max((abs(fb[j][0] - fa[j][0]) / fa[j][0]) if fa[j][0] > 0 else 1.0 for j in range(3)))
        hz[str(nh)] = out
    return {
        "status": status, "t_end": float(t_end), "event_pair": ev_pair, "energy_err": float(e_err),
        "angmom_err": float(l_err), "r_min_over_dmin": float(r_lo / orb["d_min"]),
        "r_max_over_rmax": float(r_hi / orb["r_max"]), "steps": int(steps), "cpu_integrate": cpu_int,
        "cpu_indicators": time.process_time() - t_cpu, "samples_per_period": s, "horizons": hz,
        "tol": float(c["tol"]), "prec": prec, "excursion_end": float(exc[-1]),
        "excursion_first_period": float(exc[min(len(exc) - 1, (s - 1) // stride)]),
    }


def run_job(job):
    """Worker entry point for rfi.jobs.run. job: {id, orb, rho, rho_index, k, cfg}."""
    orb, c = job["orb"], dict(DEFAULT_CONFIG)
    c.update(job.get("cfg") or {})
    try:
        x, info = sample_neighbour(orb, job["rho"], job["rho_index"], job["k"], c["base_seed"], c["phase_mode"])
        out = run_state(orb, x, c)
        out.update(info)
    except Exception as exc:  # noqa: BLE001
        out = {"status": "error", "error": repr(exc)[:300], "horizons": {}}
    out.update({"id": job["id"], "orbit": orb["id"], "rho": job["rho"], "rho_index": job["rho_index"], "k": job["k"]})
    return out


def make_jobs(orb, rhos, n_neighbours, cfg=None, tag=""):
    """One job per (rho, neighbour)."""
    return [{"id": f"{orb['id']}|{tag}|r{j}|k{k}", "orb": orb, "rho": float(rho), "rho_index": j, "k": k,
             "cfg": dict(cfg or {})} for j, rho in enumerate(rhos) for k in range(n_neighbours)]


# --------------------------------------------------------------------------------------------
# Labels, shares, intervals, flip rates, regular radius
# --------------------------------------------------------------------------------------------

def amplification(res, horizon):
    """Largest shape excursion up to the horizon divided by that of the first period; None if the
    neighbour is not alive at the horizon."""
    h = res.get("horizons", {}).get(str(int(horizon)))
    if not h or not h.get("alive"):
        return None
    return h["excursion"] / max(res.get("excursion_first_period", 0.0), 1e-300)


def classify(res, horizon, thr=None):
    """Label of one neighbour at a horizon (in periods):
    'escape', 'close', 'steplimit' (integration stopped before the horizon: escape, close approach,
    or more than max_steps_factor times the reference orbit's steps in one chunk, which in the
    controls means a tight binary has formed), 'fail' (error), 'unreliable' (energy error above
    thr['energy']), 'chaotic' (drift or MEGNO above threshold), 'regular'.
    Optional: with thr['amplification'] set (default None), a neighbour that passes both indicators
    but whose `amplification` exceeds it is labelled 'departed' (looks regular, has left the
    neighbourhood of the orbit) instead of 'regular'."""
    t = dict(DEFAULT_THRESHOLDS)
    t.update(thr or {})
    h = res.get("horizons", {}).get(str(int(horizon)))
    if res.get("status") == "error" or h is None:
        return "fail"
    if not h["alive"]:
        return res["status"] if res["status"] in ("escape", "close", "steplimit") else "fail"
    if h.get("energy_err", res.get("energy_err", 0.0)) > t["energy"]:
        return "unreliable"
    if h["drift"] > t["drift"] or h["megno"] > t["megno"] or not math.isfinite(h["megno"]):
        return "chaotic"
    if t.get("amplification") and amplification(res, horizon) > t["amplification"]:
        return "departed"
    return "regular"


def wilson(k, n, z=1.959963984540054):
    """Wilson score interval for a binomial share k / n (default 95 percent)."""
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    den = 1.0 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4.0 * n * n)) / den
    return max(0.0, mid - half), min(1.0, mid + half)


def share_table(results, horizon, thr=None):
    """Per (orbit, rho): counts of each label, regular share, Wilson 95 percent interval, and how
    the two indicators agree among the neighbours alive at the horizon."""
    t = dict(DEFAULT_THRESHOLDS)
    t.update(thr or {})
    groups = {}
    for r in results:
        groups.setdefault((r["orbit"], r["rho_index"], r["rho"]), []).append(r)
    rows = []
    for (orbit, j, rho), rs in sorted(groups.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        labs = [classify(r, horizon, t) for r in rs]
        cnt = {k: labs.count(k) for k in ("regular", "departed", "chaotic", "escape", "close", "steplimit", "unreliable", "fail")}
        nn = len(rs)
        lo, hi = wilson(cnt["regular"], nn)
        both = only_d = only_m = 0
        for r in rs:
            h = r.get("horizons", {}).get(str(int(horizon)))
            if h and h.get("alive"):
                dflag, mflag = h["drift"] > t["drift"], h["megno"] > t["megno"]
                both += dflag and mflag
                only_d += dflag and not mflag
                only_m += mflag and not dflag
        rows.append({"orbit": orbit, "rho_index": j, "rho": rho, "horizon": int(horizon), "n": nn, **cnt,
                     "share": cnt["regular"] / nn, "lo": lo, "hi": hi, "flag_both": int(both),
                     "flag_drift_only": int(only_d), "flag_megno_only": int(only_m),
                     "max_energy_err": float(max((r.get("energy_err", 0.0) for r in rs), default=0.0))})
    return rows


def flip_rate(results, horizon_a, horizon_b, thr=None):
    """Label changes between two horizons of the same runs. Returns dict with n, flips,
    regular_to_not, not_to_regular, rate."""
    a = [classify(r, horizon_a, thr) == "regular" for r in results]
    b = [classify(r, horizon_b, thr) == "regular" for r in results]
    r2n = sum(1 for p, q in zip(a, b) if p and not q)
    n2r = sum(1 for p, q in zip(a, b) if q and not p)
    n = len(results)
    return {"n": n, "flips": r2n + n2r, "regular_to_not": r2n, "not_to_regular": n2r,
            "rate": (r2n + n2r) / n if n else float("nan")}


def paired_flip_rate(results_a, results_b, horizon, thr=None):
    """Label changes between two runs of the same neighbours (matched on orbit, rho_index, k), for
    example double precision against a higher precision."""
    key = lambda r: (r["orbit"], r["rho_index"], r["k"])  # noqa: E731
    bmap = {key(r): r for r in results_b}
    n = flips = r2n = n2r = any_change = 0
    for r in results_a:
        o = bmap.get(key(r))
        if o is None:
            continue
        la, lb = classify(r, horizon, thr), classify(o, horizon, thr)
        n += 1
        any_change += la != lb
        if (la == "regular") != (lb == "regular"):
            flips += 1
            r2n += la == "regular"
            n2r += lb == "regular"
    return {"n": n, "flips": flips, "a_regular_b_not": r2n, "a_not_b_regular": n2r,
            "label_changes_any": any_change, "rate": flips / n if n else float("nan")}


def regular_radius(rows, level=0.9):
    """Summary of one orbit's share curve (rows of share_table for one orbit and horizon):
    the largest rho of the ladder such that the share is at least `level` at that rho and at every
    smaller rho of the ladder. 0.0 if the smallest rho already fails. Also returns rho_50, the
    log-interpolated rho at which the share first falls through 1/2 (None if it never does;
    0.0 if it is below 1/2 at the smallest rho)."""
    rows = sorted(rows, key=lambda r: r["rho"])
    rad = 0.0
    for r in rows:
        if r["share"] >= level:
            rad = r["rho"]
        else:
            break
    rho50 = None
    if rows and rows[0]["share"] < 0.5:
        rho50 = 0.0
    else:
        for a, b in zip(rows[:-1], rows[1:]):
            if a["share"] >= 0.5 > b["share"]:
                w = (a["share"] - 0.5) / (a["share"] - b["share"])
                rho50 = float(math.exp(math.log(a["rho"]) + w * (math.log(b["rho"]) - math.log(a["rho"]))))
                break
    return {"regular_radius": rad, "rho_50": rho50, "level": level}
