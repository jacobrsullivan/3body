"""Experiment 110 (round-3 test pipeline): the candidate size estimates, one function per candidate.

STATUS ON 26 DECEMBER 2026: DEVELOPMENT PHASE. Nothing here is frozen. Since LOGBOOK.md entry 17
the primary of round 3 is PE = min(rho_geo, 1.41 / E_perp) (r3_caps.py); `rho_geo` of this file is
its base and comparator C2, `rho_S2` comparator C1; the other functions are secondary readings.

This file is a COPY of experiments/106_refine_judge/candidates.py, made so that the round-3 freeze
covers the candidate definitions with the rest of the pipeline. Two things differ from the
original, and nothing else:
  1. `rho_geo` takes the numerical design as keyword arguments (`seed`, `ndir`, `phase_step`).
     Their defaults are the registered design (128 directions of seed [20261228, 1], every second
     phase), so a call without them is the original function. The dense reading (512 directions
     of seed [20261227, 1], all phases) is the same function with other arguments.
  2. this text.
test_r3_pipeline.py checks that every function here returns the value of the original on
development orbits. The exact definitions in words are in
results/106_refine_judge/frozen_candidates.md.

Every function takes the quantities of ONE linearly stable planar repeating orbit whose twist
status is "ok" and returns a predicted radius of the region of regular motion, in the scale-free
distance of src/rfi/neighbourhood.py. No function reads a file and none uses a measured neighbour.

Common inputs
  omega   (2,)   stability angles omega_1 <= omega_2, turns per period (rfi.normal_form.analyse)
  sigma   (2,)   Krein signs, each +1 or -1
  tau     (2,2)  twist matrix, raw units (symmetric)
  U              T |H|, period times size of the energy (the stored `action_unit`)
  kappa_exact    phase average of (|c_1|^2 + |c_2|^2) / 4 (experiment 101, section 3.1)
  c (G,2,4) complex, w (G,)   mode projections c_j(phi_g) on the G = 2,048 stretched-time phases
                              and the phase weights (experiment 101, section 3.1, steps A, B, D)
  K, m           number of circuits of the primitive orbit in the record and the whole numbers
                 m_j with omega_j = K omega'_j - m_j; K = 1, m = (0, 0) for a single circuit

Return value: a float. `math.inf` means "no limit found" (the rule then says yes at every
distance; the orbit is counted apart). `math.nan` means "undefined, abstain".
"""
from __future__ import annotations

import math

import numpy as np

ORDER_CAP = 4
SHARE = 0.5

# Reference "a L^b": the two numbers fitted by experiment 101 on the opened family (label
# "departure bound off", outcome Z; results/101_predictor_dev/assess.json, key
# labels / departure_off / fits_opened / Z / "(iv) a * L^b").
ALB_LOG10_A = -1.848417029456494
ALB_B = -1.68

# rho_cov: fixed design of experiment 101 (512 directions).
COV_SEED = (20261227, 1)
COV_NDIR = 512
COV_C_TUNED = 0.637          # one number, tuned on the opened family by experiment 105 (widths)

# rho_geo: fixed design of experiment 105 (geometry), 128 directions, every second phase.
GEO_SEED = (20261228, 1)
GEO_NDIR = 128
GEO_PHASE_STEP = 2
GEO_F12 = 0.25               # tuned on the opened family by experiment 105 (geometry)
GEO_F3 = 0.5                 # tuned on the opened family by experiment 105 (geometry)
GEO_F4 = 1.0                 # fixed by construction


def resonance_vectors(cap: int = ORDER_CAP):
    """One of each pair +k, -k with 0 < |k1| + |k2| <= cap: first non-zero component positive.
    20 vectors for cap = 4."""
    out = []
    for k1 in range(0, cap + 1):
        for k2 in range(-cap, cap + 1):
            order = abs(k1) + abs(k2)
            if order == 0 or order > cap:
                continue
            if k1 == 0 and k2 < 0:
                continue
            out.append((k1, k2))
    return out


def _check_basic(omega, sigma, tau, U=1.0, kappa=1.0):
    vals = list(np.ravel(omega)) + list(np.ravel(tau)) + [U, kappa]
    if not all(math.isfinite(float(v)) for v in vals):
        return False
    if any(int(s) not in (-1, 1) for s in sigma):
        return False
    return U > 0 and kappa > 0


# -------------------------------------------------------------------------------------------
# Reference 1 and candidate "self": the twist reach along the two action axes
# -------------------------------------------------------------------------------------------
def twist_reach(omega, sigma, tau, U, own_action_only: bool = False, cap: int = ORDER_CAP):
    """S2 (own_action_only=False) or S2self (True): (1/U) x the smallest |d_k / (tau^T k)_j| over
    resonance vectors k of order <= cap and modes j for which d_k / (tau^T k)_j has the sign
    sigma_j (zero counts). With own_action_only, pairs with k_j = 0 are left out.
    Returns (value, (k1, k2, k0, j)) or (nan, None) when no pair is admissible."""
    tau = np.asarray(tau, dtype=float)
    found = []                                      # (|action|, order, position in the list, pair)
    for pos, k in enumerate(resonance_vectors(cap)):
        x = k[0] * omega[0] + k[1] * omega[1]
        k0 = float(np.round(x))                    # an exact half goes to the even whole number
        d = k0 - x
        for j in (0, 1):
            if own_action_only and k[j] == 0:
                continue
            a = tau[0, j] * k[0] + tau[1, j] * k[1]          # (tau^T k)_j
            if a == 0.0:
                continue
            action = d / a
            if action * sigma[j] < 0:
                continue
            found.append((abs(action), abs(k[0]) + abs(k[1]), pos, (k[0], k[1], int(k0), j + 1)))
    if not found:
        return math.nan, None
    best = min(f[0] for f in found)                 # the value is the exact minimum
    # k, 2k, 3k, 4k of one line give the same action up to rounding: the pair reported is the one
    # of lowest order among those within a relative 1e-9, then the earlier k, then mode 1
    tied = [f for f in found if f[0] <= best * (1.0 + 1e-9)]
    arg = min(tied, key=lambda f: (f[1], f[2], f[3][3]))[3]
    return best / U, arg


def rho_S2(omega, sigma, tau, U, kappa_exact):
    """REFERENCE 1. rho_S2 = sqrt(S2 U / (2 pi kappa_exact)), c = 1. No tuned number."""
    if not _check_basic(omega, sigma, tau, U, kappa_exact):
        return math.nan
    s2, _ = twist_reach(omega, sigma, tau, U, own_action_only=False)
    return math.sqrt(s2 * U / (2.0 * math.pi * kappa_exact)) if math.isfinite(s2) else math.nan


def rho_self(omega, sigma, tau, U, kappa_exact):
    """Candidate of experiment 105 (empirical): rho_S2 with pairs (k, j), k_j = 0, left out."""
    if not _check_basic(omega, sigma, tau, U, kappa_exact):
        return math.nan
    s2, _ = twist_reach(omega, sigma, tau, U, own_action_only=True)
    return math.sqrt(s2 * U / (2.0 * math.pi * kappa_exact)) if math.isfinite(s2) else math.nan


def rho_tw(tau, kappa_exact):
    """Twist-only radius (no stability angle, no resonance): 1 / sqrt(2 pi kappa max|tau_ij|).
    Used by the judge as an attack ("how much is carried without any resonance")."""
    t = float(np.max(np.abs(np.asarray(tau, dtype=float))))
    if not (t > 0 and kappa_exact > 0):
        return math.nan
    return 1.0 / math.sqrt(2.0 * math.pi * kappa_exact * t)


# -------------------------------------------------------------------------------------------
# Reference 2: a L^b
# -------------------------------------------------------------------------------------------
def rho_aLb(L):
    """REFERENCE 2. 10^A x L^b with the two numbers frozen from the opened family."""
    if not (L > 0 and math.isfinite(L)):
        return math.nan
    return 10.0 ** ALB_LOG10_A * L ** ALB_B


# -------------------------------------------------------------------------------------------
# The cloud of rays of the isotropic neighbour draw
# -------------------------------------------------------------------------------------------
_DIR_CACHE: dict = {}


def fixed_directions(seed, n):
    """n unit vectors of R^4: standard normal rows from numpy.random.default_rng(seed), normalised."""
    key = (tuple(seed), int(n))
    if key not in _DIR_CACHE:
        x = np.random.default_rng(list(seed)).standard_normal((int(n), 4))
        _DIR_CACHE[key] = x / np.linalg.norm(x, axis=1)[:, None]
    return _DIR_CACHE[key]


def ray_amplitudes(c, w, xi, phase_step: int = 1):
    """|xi . c_j(phi)|^2 for every kept phase and every direction: array (rays, 2) and the
    normalised ray weights (rays,). A displacement rho B(phi) xi has |z_j|^2 = rho^2 |xi . c_j|^2."""
    c = np.asarray(c)[::phase_step]
    w = np.asarray(w, dtype=float)[::phase_step]
    proj = np.tensordot(c, xi, axes=([2], [1]))              # (G, 2, D)
    amp = (proj.real ** 2 + proj.imag ** 2).transpose(0, 2, 1).reshape(-1, 2)
    wt = np.repeat(w, xi.shape[0])
    return amp, wt / wt.sum()


def radius_at_share(level, wt, share: float = SHARE):
    """Smallest rho at which rays of weight >= share have level * rho^2 >= 1.
    inf when the rays with a positive level hold less than that weight."""
    order = np.argsort(-level, kind="mergesort")
    cw = np.cumsum(wt[order])
    i = int(np.searchsorted(cw, share * cw[-1] * (1.0 - 1e-12), side="left"))
    lam = float(level[order][min(i, len(level) - 1)])
    return 1.0 / math.sqrt(lam) if lam > 0 else math.inf


def near_lines(omega, cap: int = ORDER_CAP):
    """Distinct lines k . nu = k0 with k0 the whole number nearest to k . omega; a line is
    (k1, k2, k0) divided by the greatest common divisor of the three. List of (k1, k2, d)."""
    seen, out = set(), []
    for k in resonance_vectors(cap):
        x = k[0] * omega[0] + k[1] * omega[1]
        k0 = int(np.round(x))
        g = math.gcd(math.gcd(abs(k[0]), abs(k[1])), abs(k0))
        key = (k[0] // g, k[1] // g, k0 // g)
        if key in seen:
            continue
        seen.add(key)
        out.append((key[0], key[1], key[2] - (key[0] * omega[0] + key[1] * omega[1])))
    return out


def rho_cov(omega, sigma, tau, c, w, const: float = 1.0):
    """Candidate of experiment 105 (widths) = "FM q50" of experiment 101: the distance at which
    half of the rays (by weight) have reached the centre of a resonance line of order <= 4.
    const = 1: no tuned number. const = COV_C_TUNED: one number tuned on the opened family."""
    if not _check_basic(omega, sigma, tau):
        return math.nan
    tau = np.asarray(tau, dtype=float)
    amp, wt = ray_amplitudes(c, w, fixed_directions(COV_SEED, COV_NDIR), 1)
    e = 2.0 * math.pi * amp * np.asarray(sigma, dtype=float)[None, :]      # signed raw actions / rho^2
    level = np.full(len(e), -np.inf)
    for k1, k2, d in near_lines(omega):
        if d == 0.0:
            return 0.0
        g = (tau[0, :] * k1 + tau[1, :] * k2) / d                           # tau^T k / d
        np.maximum(level, e @ g, out=level)
    return const * radius_at_share(level, wt, SHARE)


def primitive_lines(omega, K: int = 1, m=(0, 0), cap: int = ORDER_CAP):
    """Lines of the primitive orbit on both sides of k . omega. For each k: admitted whole numbers
    n have (n + k . m) divisible by K; the largest admitted n <= k . omega and n + K are taken.
    Lines with equal (k1, k2, n) / gcd are one line, of the lowest order among the vectors that
    give it. A line with d = 0 is skipped. Returns a list of (k1, k2, n, d, order)."""
    K = int(K)
    found: dict = {}
    for k in resonance_vectors(cap):
        order = abs(k[0]) + abs(k[1])
        x = k[0] * omega[0] + k[1] * omega[1]
        r = (-(k[0] * int(m[0]) + k[1] * int(m[1]))) % K        # admitted n are r mod K
        lo = r + K * math.floor((x - r) / K)
        for n in (lo, lo + K):
            d = n - x
            if d == 0.0:
                continue
            g = math.gcd(math.gcd(abs(k[0]), abs(k[1])), abs(n))
            key = (k[0] // g, k[1] // g, n // g)
            if key not in found or order < found[key][4]:
                found[key] = (k[0], k[1], n, d, order)
    return list(found.values())


def sits_on_a_line(omega, K: int = 1, m=(0, 0), cap: int = ORDER_CAP) -> bool:
    """True when k . omega is exactly an admitted whole number for some k of order <= cap (d = 0).
    The normal form is not defined there: the pipeline abstains for such an orbit and counts it."""
    K = int(K)
    for k in resonance_vectors(cap):
        x = k[0] * omega[0] + k[1] * omega[1]
        r = (-(k[0] * int(m[0]) + k[1] * int(m[1]))) % K
        lo = r + K * math.floor((x - r) / K)
        if lo - x == 0.0:
            return True
    return False


def rho_geo(omega, sigma, tau, U, c, w, K: int = 1, m=(0, 0),
            f12: float = GEO_F12, f3: float = GEO_F3, f4: float = GEO_F4,
            seed=GEO_SEED, ndir: int = GEO_NDIR, phase_step: int = GEO_PHASE_STEP):
    """Candidate of experiment 105 (geometry), `frac_prim`: the distance at which half of the rays
    have reached the share f_order of the way (in action) to a line of the primitive orbit.
    f12 and f3 were tuned on the opened family; f4 = 1 is fixed. (f12 = f3 = f4 = 1 gives the
    untuned candidate `first_prim`.) seed, ndir, phase_step: the numerical design; the defaults
    are the registered one, and (COV_SEED, COV_NDIR, 1) is the dense reading.

    Note on the cache: `fixed_directions` keeps each design in memory per process."""
    if not _check_basic(omega, sigma, tau, U):
        return math.nan
    tau_hat = np.asarray(tau, dtype=float) * float(U)
    amp, wt = ray_amplitudes(c, w, fixed_directions(seed, ndir), phase_step)
    a = 2.0 * math.pi * amp * np.asarray(sigma, dtype=float)[None, :] / float(U)
    frac = {1: f12, 2: f12, 3: f3, 4: f4}
    level = np.full(len(a), -np.inf)
    for k1, k2, _n, d, order in primitive_lines(omega, K, m):
        g = (tau_hat[0, :] * k1 + tau_hat[1, :] * k2) / d
        np.maximum(level, (a @ g) / frac[order], out=level)
    return radius_at_share(level, wt, SHARE)


# -------------------------------------------------------------------------------------------
# The yes/no reading
# -------------------------------------------------------------------------------------------
def predict_regular(rho, radius, linearly_stable: bool = True, twist_ok: bool = True):
    """1: "regular at distance rho for the measurement horizon"; 0: not; None: abstain.
    Linearly unstable orbits get 0. An undefined radius, an undecided verdict or a twist status
    other than "ok" give an abstention."""
    if linearly_stable is None or not twist_ok:
        return None
    if not linearly_stable:
        return 0
    if radius is None or (isinstance(radius, float) and math.isnan(radius)):
        return None
    return 1 if rho <= radius else 0
