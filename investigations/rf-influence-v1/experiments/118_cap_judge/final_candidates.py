"""Experiment 118: the candidate radii proposed for the pre-registered test of round 3, in one module.

DEVELOPMENT PHASE. Nothing here is frozen: the protocol freezes, not this file. The definitions in
words, with every fixed number, tie rule and undefined case, are in
results/118_cap_judge/frozen_candidates_v2.md; this module is that text as code. It was written
from the written definitions (results/106_refine_judge/frozen_candidates.md,
experiments/115_lagrange_verify/capped_radius.py, experiments/117_validity_cap/validity_cap.py,
module texts), not copied from the code of those experiments. What it shares with them is listed
at the end of this text.

The rule that is tested
-----------------------
"The neighbours of a repeating planar three-body orbit at distance rho are regular over the
horizon exactly when the orbit is linearly stable and rho <= rho_pred", rho_pred from the orbit
alone. rho is the scale-free distance of src/rfi/neighbourhood.py.

Radii (all from one orbit record; no neighbour is used)
-------------------------------------------------------
rho_geo     resonance reach: the distance at which half of a fixed cloud of displacements has
            reached a set fraction of the way, in action, to a resonance line of order <= 4.
            Three tuned numbers (line fractions, tuned on the opened family).  -> comparator C2
rho_S2      twist reach along the two action axes. No tuned number.              -> comparator C1
E_perp      lowest-order excursion of the shape per unit displacement, reached by half of the
            same cloud; cap_E = C_E / E_perp.  C_E = 1.41, tuned on 24 Lagrange orbits.
N3          1 / sqrt(h3_max x kappa_exact): the distance at which the largest cubic coefficient
            of the normalising change of variables of the return map, times the mean squared
            mode amplitude of a unit displacement, equals 1; cap_N = C_N x N3.  C_N tuned on the
            same 24 Lagrange orbits.  h3_max is taken AT THE RECORD'S STARTING STATE in the chart
            of rfi.normal_form: it is a quantity of the record, not of the orbit.
PE          min(rho_geo, cap_E)       excursion cap
PN          min(rho_geo, cap_N)       normal-form cap
PEN         min(rho_geo, cap_E, cap_N)
rho_cov_c   0.637 x the distance at which half of a denser cloud reaches the nearest lines
            (one tuned number); reported with the chosen cap, no bar.
C0          one radius for every orbit of a set, refitted on the measured sample (function
            refit_one_radius): it uses the outcomes and so has every advantage.

Two names record which radius is the primary. PRIMARY_BY_RULE = "PN" is the outcome of the
selection rule of LOGBOOK.md entry 16, decision 3, applied to the letter on the development data
(results/118_cap_judge/rule.json): this experiment's result. PRIMARY_OF_LOGBOOK_ENTRY_17 = "PE"
records, for the reader, the coordinator's decision of LOGBOOK.md entry 17 (26 December 2026,
06:53 GMT, written after this experiment's verdict): a stated departure from the tie clause of
the rule. This experiment did not make that decision. primary() has no default: the caller says
which radius is meant.

Functions the test pipeline is meant to copy
--------------------------------------------
Inputs from an orbit record (these integrate; they import rfi lazily):
  linear_frame(orb, omega)            c_j(phi), w, Krein signs, kappa_exact, shape functional
  cover_of_record(orb, omega)         K and m of the primitive orbit (a second calculation)
  h3_max_of_record(state0, masses, period, relative_rotation)   the stored h3_max, recomputed
  normalising_map(P1, P2, P3, JS)     the change of variables, from the order-3 return map
Radii and readings (numpy only):
  rho_geo, rho_S2, rho_cov, E_perp, N3, cap_E, cap_N, capped, cap_binds, radii_of_orbit, primary,
  scope, predict_regular, refit_one_radius
Scoring (numpy only): measured_radius, x_value, near_pairs, score_set

Undefined cases: every function returns NaN (abstain; the pipeline counts it) or +infinity ("no
limit found"; counted and reported apart) as stated in its text; none raises on a bad orbit.

Shared with other experiments (not written again here): the integrator and rotation matrix of
rfi.dynamics, the basis of the reduced normal space rfi.neighbourhood.normal_basis, and for
h3_max_of_record the chart and the order-3 return map of rfi.normal_form (to_reduced, refine,
Frame, reduced_map_jet). Everything else is this module's own code.
"""
from __future__ import annotations

import itertools
import math

import numpy as np

# ------------------------------------------------------------------------------------------------
# fixed numbers
# ------------------------------------------------------------------------------------------------
ORDER_CAP = 4                    # resonance vectors of order 1 to 4 (20 vectors)
SHARE = 0.5                      # the share that defines rho_50
F_ORDER = {1: 0.25, 2: 0.25, 3: 0.5, 4: 1.0}     # line fractions of rho_geo (tuned on the opened family; f_4 fixed)
GEO_SEED, GEO_NDIR, GEO_PHASE_STEP = (20261228, 1), 128, 2      # cloud of rho_geo, E_perp
COV_SEED, COV_NDIR, COV_CONST = (20261227, 1), 512, 0.637       # cloud and constant of rho_cov_c
N_PHASES = 2048                  # phases equally spaced in the stretched time
N_FINE = 32768                   # equal time steps from which the stretched time is built
TOL = 1e-18                      # integrator tolerance (rfi.dynamics.integrator)
C_E = 1.41                       # excursion cap constant (experiment 115; 24 Lagrange tuning orbits)
N_ANGLE = 180                    # directions orthogonal to the tangent of the shape curve
TANGENT_FLOOR = 1e-6             # a phase with |t| below this x max|t| is a turning point and is left out
EIG_TOL = 1e-4                   # largest admitted miss between an eigenvalue and exp(2 pi i omega_j)
TURN_MAX = 8                     # more turning points than this: value returned, orbit reported apart
C_N = 5.12                       # normal-form cap constant (same 24 orbits, same rule; rule.json)
K_MAX, K_TOL = 6, 1e-4           # a record is K circuits when the state at T / K returns to this accuracy
NF_TOLS = (1e-15, 1e-18)         # tolerances of the frozen preparation; h3_max comes from the last
SCOPE = {"angle_min_distance": 0.003, "min_turns": 20.0, "line_order_cap": 4}
PRIMARY_BY_RULE = "PN"               # outcome of the rule of LOGBOOK entry 16, decision 3, to the letter (rule.json)
PRIMARY_OF_LOGBOOK_ENTRY_17 = "PE"   # the coordinator's decision of entry 17, recorded here; not made by this experiment
PAIRS = ((0, 1), (0, 2), (1, 2))


# ------------------------------------------------------------------------------------------------
# small helpers
# ------------------------------------------------------------------------------------------------
def resonance_vectors(cap: int = ORDER_CAP):
    """One of each pair k, -k with 0 < |k1| + |k2| <= cap (leading non-zero component positive)."""
    out = []
    for k1 in range(0, cap + 1):
        for k2 in range(-cap, cap + 1):
            if 0 < abs(k1) + abs(k2) <= cap and not (k1 == 0 and k2 < 0):
                out.append((k1, k2))
    return out


_DIRS: dict = {}


def cloud_directions(seed, n):
    """n unit vectors of R^4: rows of numpy.random.default_rng(seed).standard_normal((n, 4)),
    each divided by its length."""
    key = (tuple(int(s) for s in seed), int(n))
    if key not in _DIRS:
        z = np.random.default_rng(list(key[0])).standard_normal((key[1], 4))
        _DIRS[key] = z / np.sqrt((z * z).sum(axis=1))[:, None]
    return _DIRS[key]


def half_weight_level(values, weights, share: float = SHARE):
    """The value that rays of weight `share` reach or exceed: values sorted in decreasing order
    (a sort that keeps the order of equal values); the earliest position at which the cumulated weight reaches
    share x total x (1 - 1e-12)."""
    v = np.asarray(values, dtype=float)
    wt = np.asarray(weights, dtype=float)
    order = np.argsort(-v, kind="stable")
    cum = np.cumsum(wt[order])
    pos = int(np.searchsorted(cum, share * cum[-1] * (1.0 - 1e-12), side="left"))
    return float(v[order[min(pos, len(v) - 1)]])


def _finite(*vals):
    try:
        return all(math.isfinite(float(v)) for v in vals)
    except (TypeError, ValueError):
        return False


def _signs_ok(sigma):
    try:
        return len(sigma) == 2 and all(int(s) in (-1, 1) for s in sigma)
    except (TypeError, ValueError):
        return False


def _mode_squares(c, w, dirs, phase_step):
    """|xi . c_j(phi)|^2 for every kept phase and direction: (rays, 2), and ray weights summing to 1.
    Ray order: phase by phase, inside a phase direction by direction."""
    cc = np.asarray(c)[::phase_step]                       # (g, 2, 4)
    ww = np.asarray(w, dtype=float)[::phase_step]
    p = np.einsum("gjk,dk->gdj", cc, dirs)                 # (g, d, 2) complex
    sq = (p.real ** 2 + p.imag ** 2).reshape(-1, 2)
    wt = np.repeat(ww, len(dirs))
    return sq, wt / wt.sum()


# ------------------------------------------------------------------------------------------------
# resonance lines
# ------------------------------------------------------------------------------------------------
def lines_of_primitive(omega, K: int = 1, m=(0, 0), cap: int = ORDER_CAP):
    """Lines of the primitive orbit on both sides of k . omega. For each vector k the admitted
    whole numbers n are those with n + k . m a multiple of K; the largest admitted n <= k . omega
    and n + K are taken. A line with d = n - k . omega = 0 is skipped. Lines with the same
    (k1, k2, n) / gcd are one line; its order is the lowest |k1| + |k2| among the vectors that give
    it. Returns a list of (k1, k2, n, d, order)."""
    K = int(K)
    best: dict = {}
    for k1, k2 in resonance_vectors(cap):
        order = abs(k1) + abs(k2)
        x = k1 * float(omega[0]) + k2 * float(omega[1])
        res = (-(k1 * int(m[0]) + k2 * int(m[1]))) % K
        n_low = res + K * math.floor((x - res) / K)
        for n in (n_low, n_low + K):
            d = n - x
            if d == 0.0:
                continue
            g = math.gcd(math.gcd(abs(k1), abs(k2)), abs(n))
            key = (k1 // g, k2 // g, n // g)
            if key not in best or order < best[key][4]:
                best[key] = (k1, k2, n, d, order)
    return list(best.values())


def on_a_line(omega, K: int = 1, m=(0, 0), cap: int = ORDER_CAP) -> bool:
    """True when k . omega equals an admitted whole number exactly for a vector of order <= cap."""
    K = int(K)
    for k1, k2 in resonance_vectors(cap):
        x = k1 * float(omega[0]) + k2 * float(omega[1])
        res = (-(k1 * int(m[0]) + k2 * int(m[1]))) % K
        if res + K * math.floor((x - res) / K) - x == 0.0:
            return True
    return False


def nearest_lines(omega, cap: int = ORDER_CAP):
    """For rho_cov: per vector k the whole number k0 nearest to k . omega (an exact half goes to
    the even number), the triple divided by its greatest common divisor, repeats dropped.
    Returns a list of (k1, k2, d) with d = k0 - k . omega of the reduced triple."""
    seen, out = set(), []
    for k1, k2 in resonance_vectors(cap):
        k0 = int(np.round(k1 * float(omega[0]) + k2 * float(omega[1])))
        g = math.gcd(math.gcd(abs(k1), abs(k2)), abs(k0))
        key = (k1 // g, k2 // g, k0 // g)
        if key in seen:
            continue
        seen.add(key)
        out.append((key[0], key[1], key[2] - (key[0] * float(omega[0]) + key[1] * float(omega[1]))))
    return out


# ------------------------------------------------------------------------------------------------
# the radii
# ------------------------------------------------------------------------------------------------
def rho_geo(omega, sigma, tau, U, c, w, K: int = 1, m=(0, 0), fractions=None, seed=GEO_SEED, ndir=GEO_NDIR,
            phase_step=GEO_PHASE_STEP):
    """Resonance reach (frozen_candidates_v2.md section 3). NaN: abstain. +inf: no limit found."""
    if not (_finite(*np.ravel(omega), *np.ravel(tau), U) and _signs_ok(sigma) and float(U) > 0.0):
        return math.nan
    frac = F_ORDER if fractions is None else fractions
    tau_hat = np.asarray(tau, dtype=float) * float(U)
    sq, wt = _mode_squares(c, w, cloud_directions(seed, ndir), phase_step)
    act = 2.0 * math.pi * sq * np.asarray(sigma, dtype=float)[None, :] / float(U)     # signed actions per rho^2
    level = np.full(len(act), -math.inf)
    for k1, k2, _n, d, order in lines_of_primitive(omega, K, m):
        gvec = (tau_hat.T @ np.array([k1, k2], dtype=float)) / d
        level = np.maximum(level, (act @ gvec) / frac[order])
    lam = half_weight_level(level, wt)
    return 1.0 / math.sqrt(lam) if lam > 0.0 else math.inf


def twist_reach(omega, sigma, tau, U):
    """S2 = (1 / U) x the smallest |d / a| over the admissible pairs (k, j): a = (tau^T k)_j != 0 and
    (d / a) sigma_j >= 0, d = k0 - k . omega with k0 the whole number nearest to k . omega.
    Returns (S2, (k1, k2, k0, j)) or (nan, None). Pair reported: among pairs within a relative 1e-9
    of the minimum, the lowest order, then the earlier k, then mode 1."""
    tau = np.asarray(tau, dtype=float)
    cands = []
    for pos, (k1, k2) in enumerate(resonance_vectors()):
        x = k1 * float(omega[0]) + k2 * float(omega[1])
        k0 = float(np.round(x))
        d = k0 - x
        for j in (0, 1):
            a = tau[0, j] * k1 + tau[1, j] * k2
            if a == 0.0 or (d / a) * int(sigma[j]) < 0:
                continue
            cands.append((abs(d / a), abs(k1) + abs(k2), pos, j + 1, (k1, k2, int(k0), j + 1)))
    if not cands:
        return math.nan, None
    least = min(t[0] for t in cands)
    tied = [t for t in cands if t[0] <= least * (1.0 + 1e-9)]
    return least / float(U), min(tied, key=lambda t: t[1:4])[4]


def rho_S2(omega, sigma, tau, U, kappa_exact):
    """Comparator C1: sqrt(S2 U / (2 pi kappa_exact)). No tuned number. NaN: abstain."""
    if not (_finite(*np.ravel(omega), *np.ravel(tau), U, kappa_exact) and _signs_ok(sigma)
            and float(U) > 0.0 and float(kappa_exact) > 0.0):
        return math.nan
    s2, _ = twist_reach(omega, sigma, tau, U)
    return math.sqrt(s2 * float(U) / (2.0 * math.pi * float(kappa_exact))) if math.isfinite(s2) else math.nan


def rho_cov(omega, sigma, tau, c, w, const: float = COV_CONST):
    """rho_cov_c: const x the distance at which half of the dense cloud (512 directions, all
    phases) has reached the nearest line of some vector of order <= 4. 0 when a line has d = 0."""
    if not (_finite(*np.ravel(omega), *np.ravel(tau)) and _signs_ok(sigma)):
        return math.nan
    tau = np.asarray(tau, dtype=float)
    sq, wt = _mode_squares(c, w, cloud_directions(COV_SEED, COV_NDIR), 1)
    act = 2.0 * math.pi * sq * np.asarray(sigma, dtype=float)[None, :]
    level = np.full(len(act), -math.inf)
    for k1, k2, d in nearest_lines(omega):
        if d == 0.0:
            return 0.0
        level = np.maximum(level, act @ ((tau.T @ np.array([k1, k2], dtype=float)) / d))
    lam = half_weight_level(level, wt)
    return float(const) / math.sqrt(lam) if lam > 0.0 else math.inf


def pareto_front(points):
    """The points of an (n, 2) array of non-negative numbers that no other point exceeds in both
    coordinates. The largest a_1 h_1 + a_2 h_2 with a_1, a_2 >= 0 is attained on them."""
    p = np.asarray(points, dtype=float)
    p = p[np.lexsort((-p[:, 1], -p[:, 0]))]              # one coordinate falling, then the other
    run = np.maximum.accumulate(p[:, 1])
    keep = np.ones(len(p), dtype=bool)
    keep[1:] = p[1:, 1] > run[:-1]
    return p[keep]


def E_perp(c, w, shape_points, seed=GEO_SEED, ndir=GEO_NDIR, phase_step=GEO_PHASE_STEP):
    """Lowest-order excursion of the shape per unit displacement reached by half of the cloud of
    rho_geo. shape_points: the (h_1, h_2) of linear_frame. Ray (g, d): a_j = |xi_d . c_j(phi_g)|,
    A = 2 max over the points of (a_1 h_1 + a_2 h_2); E_perp = the A that rays of weight 1/2 reach."""
    pts = np.asarray(shape_points, dtype=float)
    if pts.ndim != 2 or len(pts) == 0:
        return math.nan
    sq, wt = _mode_squares(c, w, cloud_directions(seed, ndir), phase_step)
    amp = np.sqrt(sq)
    best = np.full(len(amp), -math.inf)
    for i in range(0, len(pts), 48):
        best = np.maximum(best, (amp @ pts[i:i + 48].T).max(axis=1))
    e = 2.0 * half_weight_level(best, wt)
    return e if (math.isfinite(e) and e > 0.0) else math.nan


def N3(h3_max, kappa_exact):
    """1 / sqrt(h3_max x kappa_exact); NaN when an input is missing, non-finite or not positive."""
    if not _finite(h3_max, kappa_exact) or float(h3_max) <= 0.0 or float(kappa_exact) <= 0.0:
        return math.nan
    return 1.0 / math.sqrt(float(h3_max) * float(kappa_exact))


def cap_E(e_perp, c_e: float = C_E):
    """C_E / E_perp; NaN when E_perp is undefined."""
    if not _finite(e_perp) or float(e_perp) <= 0.0:
        return math.nan
    return float(c_e) / float(e_perp)


def cap_N(n3, c_n: float = C_N):
    """C_N x N3; NaN when N3 is undefined."""
    if not _finite(n3) or float(n3) <= 0.0:
        return math.nan
    return float(c_n) * float(n3)


def capped(radius, *caps):
    """min(radius, caps...). NaN when the radius is NaN or negative or a cap is NaN (abstain).
    A radius of +infinity gives the smallest cap."""
    try:
        vals = [float(radius)] + [float(v) for v in caps]
    except (TypeError, ValueError):
        return math.nan
    if any(math.isnan(v) for v in vals) or vals[0] < 0.0 or any(v <= 0.0 for v in vals[1:]):
        return math.nan
    return min(vals)


def cap_binds(radius, cap) -> bool:
    """True when the cap gives the radius: cap strictly below the base radius."""
    r = capped(radius, cap)
    return bool(not math.isnan(r) and float(cap) < float(radius))


def radii_of_orbit(rg, rs2, rcov_c, e_perp, n3, c_e: float = C_E, c_n: float = C_N):
    """Every radius of the proposal from the five numbers of one orbit."""
    ce, cn = cap_E(e_perp, c_e), cap_N(n3, c_n)
    return {"rho_geo": float(rg), "rho_S2": float(rs2), "rho_cov_c": float(rcov_c),
            "cap_E": ce, "cap_N": cn, "PE": capped(rg, ce), "PN": capped(rg, cn), "PEN": capped(rg, ce, cn),
            "rho_cov_c_PE": capped(rcov_c, ce), "rho_cov_c_PN": capped(rcov_c, cn),
            "PE_binds": cap_binds(rg, ce), "PN_binds": cap_binds(rg, cn)}


def primary(rg, e_perp, n3, which: str, c_e: float = C_E, c_n: float = C_N):
    """The primary radius P. which = "PN": min(rho_geo, C_N x N3) (PRIMARY_BY_RULE);
    which = "PE": min(rho_geo, C_E / E_perp) (PRIMARY_OF_LOGBOOK_ENTRY_17); which = "rho_geo": no
    cap. There is no default."""
    if which == "PN":
        return capped(rg, cap_N(n3, c_n))
    if which == "PE":
        return capped(rg, cap_E(e_perp, c_e))
    if which == "rho_geo":
        return float(rg)
    raise ValueError("which must be 'PN', 'PE' or 'rho_geo'")


def scope(verdict, twist_status, omega, K: int = 1, m=(0, 0), horizon: int = 2000):
    """The scope condition of round 3 from the orbit alone. Returns the flags and 'in_scope':
    linearly stable (verdict 'stable' of labeller A), twist status 'ok', both stability angles at
    least 0.003 from 0 and from 1/2, at least 20 turns of the slower angle within the horizon, and
    not exactly on a line of order <= 4."""
    out = {"linearly_stable": verdict == "stable", "twist_ok": twist_status == "ok", "away_from_0_and_half": None,
           "turns_of_slower_angle": None, "enough_turns": None, "on_a_line": None, "in_scope": False}
    if omega is None or len(omega) != 2 or not _finite(*omega):
        return out
    fold = [min(float(a) % 1.0, 1.0 - float(a) % 1.0) for a in omega]
    out["away_from_0_and_half"] = bool(all(f >= SCOPE["angle_min_distance"] and 0.5 - f >= SCOPE["angle_min_distance"]
                                           for f in fold))
    out["turns_of_slower_angle"] = float(horizon * min(fold))
    out["enough_turns"] = bool(out["turns_of_slower_angle"] >= SCOPE["min_turns"])
    out["on_a_line"] = on_a_line(omega, K, m, SCOPE["line_order_cap"])
    out["in_scope"] = bool(out["linearly_stable"] and out["twist_ok"] and out["away_from_0_and_half"]
                           and out["enough_turns"] and not out["on_a_line"])
    return out


def predict_regular(rho, radius, linearly_stable=True, in_scope=True):
    """The yes/no rule: True ("regular at distance rho over the horizon"), False, or None (abstain).
    A linearly unstable orbit gets False at every rho. A tie rho == radius counts as True."""
    if linearly_stable is False:
        return False
    if linearly_stable is None or not in_scope:
        return None
    if radius is None or math.isnan(float(radius)):
        return None
    return bool(float(rho) <= float(radius))


# ------------------------------------------------------------------------------------------------
# scoring
# ------------------------------------------------------------------------------------------------
def measured_radius(rhos, shares, censor: float = 3.0):
    """rho_50 and its code from one share curve. Going up the ladder, the lowest pair of
    consecutive rungs (a, b) with share(a) >= 1/2 > share(b); rho_50 = a (b / a)^t,
    t = (share(a) - 1/2) / (share(a) - share(b)). Code 0. Share below 1/2 at the smallest rung:
    (smallest rung / censor, -1). Share never falls through 1/2: (largest rung x censor, +1)."""
    idx = np.argsort(np.asarray(rhos, dtype=float), kind="stable")
    r = np.asarray(rhos, dtype=float)[idx]
    s = np.asarray(shares, dtype=float)[idx]
    if s[0] < 0.5:
        return float(r[0] / censor), -1
    for a in range(len(r) - 1):
        if s[a] >= 0.5 > s[a + 1]:
            t = (s[a] - 0.5) / (s[a] - s[a + 1])
            return float(r[a] * (r[a + 1] / r[a]) ** t), 0
    return float(r[-1] * censor), 1


def x_value(rho50, code, predicted):
    """x = log10(measured rho_50 / predicted radius); NaN for a censored radius or a radius that
    is not a positive finite number."""
    if int(code) != 0 or not _finite(predicted) or float(predicted) <= 0.0:
        return math.nan
    return math.log10(float(rho50) / float(predicted))


def near_pairs(rho50, pair_orbit, pair_rho):
    """Mask of the near pairs: |log10(rung / rho_50 of the orbit)| <= 0.5 (a censored radius enters
    with its coded value)."""
    r50 = np.asarray(rho50, dtype=float)[np.asarray(pair_orbit, dtype=int)]
    return np.abs(np.log10(np.asarray(pair_rho, dtype=float) / r50)) <= 0.5 + 1e-12


def score_set(rho50, code, predicted, pair_orbit, pair_rho, pair_share):
    """Scores of one radius on one set. rho50, code, predicted: per orbit (predicted may be one
    number). pair_*: one entry per (orbit, rung). Returns orbits, scored (x defined), median_x,
    half_width (half of the 16 % to 84 % range of x), near_pairs, near_right, share_right,
    within_factor_2."""
    r50 = np.asarray(rho50, dtype=float)
    cd = np.asarray(code, dtype=int)
    pred = np.broadcast_to(np.asarray(predicted, dtype=float), r50.shape)
    po = np.asarray(pair_orbit, dtype=int)
    pr = np.asarray(pair_rho, dtype=float)
    ps = np.asarray(pair_share, dtype=float)
    xs = np.array([x_value(a, b, p) for a, b, p in zip(r50, cd, pred)])
    xs = xs[~np.isnan(xs)]
    use = near_pairs(r50, po, pr) & ~np.isnan(pred[po])
    right = use & ((pr <= pred[po]) == (ps >= 0.5))
    out = {"orbits": int(len(r50)), "scored": int(len(xs)), "near_pairs": int(use.sum()), "near_right": int(right.sum()),
           "share_right": float(right.sum() / use.sum()) if use.any() else math.nan,
           "median_x": math.nan, "half_width": math.nan, "within_factor_2": 0}
    if len(xs):
        p16, p50, p84 = np.percentile(xs, [16, 50, 84])
        out.update(median_x=float(p50), half_width=float((p84 - p16) / 2.0),
                   within_factor_2=int((np.abs(xs) <= math.log10(2.0)).sum()))
    return out


def refit_one_radius(rho50, pair_orbit, pair_rho, pair_share):
    """Comparator C0: one radius for every orbit of the set, refitted on the measured sample.
    Cuts: smallest rung / 2, the geometric means of consecutive rungs, largest rung x 2; the cut
    with the most near pairs right (the smallest such cut on a tie)."""
    r50 = np.asarray(rho50, dtype=float)
    po = np.asarray(pair_orbit, dtype=int)
    pr = np.asarray(pair_rho, dtype=float)
    ps = np.asarray(pair_share, dtype=float)
    rungs = np.unique(pr)
    cuts = np.concatenate([[rungs[0] / 2.0], np.sqrt(rungs[:-1] * rungs[1:]), [2.0 * rungs[-1]]])
    use = near_pairs(r50, po, pr)
    yes = ps >= 0.5
    counts = [int((use & ((pr <= cut) == yes)).sum()) for cut in cuts]
    return float(cuts[int(np.argmax(counts))])


# ------------------------------------------------------------------------------------------------
# inputs from an orbit record: the linear frame
# ------------------------------------------------------------------------------------------------
def _stretch(q):
    """g = (sum over pairs of r_ij^-2)^(-3/4) for positions (..., 3, 2)."""
    tot = 0.0
    for i, j in PAIRS:
        tot = tot + 1.0 / ((q[..., j, :] - q[..., i, :]) ** 2).sum(axis=-1)
    return tot ** (-0.75)


def _mass_form(masses):
    """J with Omega(a, b) = a^T J b = sum_i m_i (a_q,i . b_v,i - a_v,i . b_q,i)."""
    d = np.diag(np.repeat(np.asarray(masses, dtype=float), 2))
    z = np.zeros((6, 6))
    return np.block([[z, d], [-d, z]])


def _rhs(x, masses):
    q, v = x[:6].reshape(3, 2), x[6:].reshape(3, 2)
    acc = np.zeros((3, 2))
    for i, j in PAIRS:
        d = q[j] - q[i]
        r3 = float(d @ d) ** 1.5
        acc[i] += masses[j] * d / r3
        acc[j] -= masses[i] * d / r3
    return np.concatenate([v.ravel(), acc.ravel()])


def _shape_gradient(x, ell):
    """d (r12, r13, r23) / d state, divided by ell: (3, 12)."""
    q = x[:6].reshape(3, 2)
    out = np.zeros((3, 12))
    for row, (i, j) in enumerate(PAIRS):
        d = q[j] - q[i]
        d = d / math.sqrt(float(d @ d))
        out[row, 2 * j:2 * j + 2] = d
        out[row, 2 * i:2 * i + 2] = -d
    return out / ell


def stretched_phases(state0, masses, period):
    """Fractions of the period of the N_PHASES phases equally spaced in the stretched time
    (ds = dt / g), starting at the record's starting state."""
    from rfi import dynamics as dyn
    fine = dyn.propagate(np.asarray(state0, dtype=float), np.asarray(masses, dtype=float), period, 2,
                         grid=period * np.arange(N_FINE + 1) / N_FINE)
    inv_g = 1.0 / _stretch(fine[:, :6].reshape(-1, 3, 2))
    s = np.concatenate([[0.0], np.cumsum(0.5 * (inv_g[1:] + inv_g[:-1]))])
    return np.interp(np.arange(N_PHASES) * s[-1] / N_PHASES, s, np.arange(N_FINE + 1) / N_FINE)


def linear_frame(orb, omega, with_shape: bool = True):
    """One period of the variational equations of order 1 of one planar orbit.

    orb: state0 (12 numbers, centre of mass at rest at the origin), masses, period,
    relative_rotation, ell, u (rfi.neighbourhood.prepare_orbit). omega: the two stored stability
    angles, omega_1 <= omega_2, turns per period.
    Returns a dict: c (N_PHASES, 2, 4) complex, w (N_PHASES,), sigma, kappa_exact, eig_miss,
    monodromy M and mode vectors v (2, 12); with_shape also shape_points (Pareto front of the
    points (h_1, h_2)), n_turning, n_eval, tangent_ratio_min."""
    from rfi import dynamics as dyn
    from rfi import neighbourhood as nb
    masses = np.asarray(orb["masses"], dtype=float)
    x0 = np.asarray(orb["state0"], dtype=float)
    T, theta = float(orb["period"]), float(orb.get("relative_rotation") or 0.0)
    ell, u = float(orb["ell"]), float(orb["u"])
    frac = stretched_phases(x0, masses, T)
    ta = dyn.integrator(2, 1, 0, TOL)
    ta.time = 0.0
    ta.pars[:] = masses
    ta.state[:12] = x0
    ta.state[12:] = np.eye(12).ravel()
    sol = np.asarray(ta.propagate_grid(np.concatenate([frac, [1.0]]) * T)[-1])
    X, Phi = sol[:, :12], sol[:, 12:].reshape(-1, 12, 12)
    w = _stretch(X[:N_PHASES, :6].reshape(-1, 3, 2))
    w = w / w.sum()
    J = _mass_form(masses)
    M = dyn.rotation_matrix(-theta, 2) @ Phi[N_PHASES]
    ev, vec = np.linalg.eig(M)
    free = list(range(12))
    modes, sigma, miss = [], [], 0.0
    for j in range(2):
        target = np.exp(2j * math.pi * float(omega[j]))
        i = min(free, key=lambda n: abs(ev[n] - target))
        free.remove(i)
        miss = max(miss, float(abs(ev[i] - target)))
        v = vec[:, i]
        om = float(v.real @ J @ v.imag)
        sigma.append(1 if om > 0 else -1)
        modes.append(v / math.sqrt(2.0 * abs(om)))
    V = np.array(modes)                                              # (2, 12)
    c = np.empty((N_PHASES, 2, 4), dtype=complex)
    for g in range(N_PHASES):
        B = nb.normal_basis(X[g], masses, 2, ell, u)
        if B.shape[1] != 4:
            raise RuntimeError("the reduced normal space is not 4-dimensional")
        c[g] = (B.T @ (J @ (Phi[g] @ V.T))).T
    kappa = float(w @ ((np.abs(c) ** 2).sum(axis=(1, 2)) / 4.0))
    out = {"c": c, "w": w, "sigma": sigma, "kappa_exact": kappa, "eig_miss": miss, "M": M, "v": V, "tfrac": frac}
    if not with_shape:
        return out
    tang = np.empty((N_PHASES, 3))
    SV = np.empty((N_PHASES, 2, 3), dtype=complex)                   # S Phi v_j
    for g in range(N_PHASES):
        S = _shape_gradient(X[g], ell)
        tang[g] = S @ _rhs(X[g], masses)
        SV[g] = (S @ (Phi[g] @ V.T)).T
    tn = np.sqrt((tang * tang).sum(axis=1))
    turning = (tn < TANGENT_FLOOR * tn.max()) | (tn == 0.0)
    alpha = math.pi * (np.arange(N_ANGLE) + 0.5) / N_ANGLE
    ca, sa = np.cos(alpha), np.sin(alpha)
    fronts = []
    for g in np.nonzero(~turning)[0]:
        t = tang[g] / tn[g]
        b = np.array([1.0, 0.0, 0.0]) if abs(t[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
        e1 = np.cross(t, b)
        e1 = e1 / math.sqrt(float(e1 @ e1))
        e2 = np.cross(t, e1)
        nvec = ca[:, None] * e1[None, :] + sa[:, None] * e2[None, :]     # (N_ANGLE, 3)
        fronts.append(pareto_front(np.abs(nvec @ SV[g].T)))
    out.update(shape_points=pareto_front(np.concatenate(fronts)) if fronts else np.zeros((0, 2)),
               n_turning=int(turning.sum()), n_eval=int(N_PHASES),
               tangent_ratio_min=float(tn.min() / tn.max()) if tn.max() > 0 else math.nan)
    return out


def E_perp_of_orbit(orb, omega, frame=None):
    """E_perp of one orbit with the undefined cases of frozen_candidates_v2.md section 5.
    Returns (value or NaN, info)."""
    info = {"turning_points": None, "eig_miss": None, "report_apart": False, "reason": ""}
    if orb.get("rigid"):
        info["reason"] = "relative equilibrium"
        return math.nan, info
    if not _finite(*omega):
        info["reason"] = "non-finite angle"
        return math.nan, info
    fr = linear_frame(orb, omega) if frame is None else frame
    info["turning_points"], info["eig_miss"] = fr["n_turning"], fr["eig_miss"]
    if fr["eig_miss"] > EIG_TOL:
        info["reason"] = "the stored angles are not eigenvalue angles of this record"
        return math.nan, info
    if fr["n_turning"] >= fr["n_eval"] or len(fr["shape_points"]) == 0:
        info["reason"] = "relative equilibrium"
        return math.nan, info
    e = E_perp(fr["c"], fr["w"], fr["shape_points"])
    if math.isnan(e):
        info["reason"] = "E_perp is not a positive finite number"
        return math.nan, info
    info["report_apart"] = fr["n_turning"] > TURN_MAX
    return e, info


# ------------------------------------------------------------------------------------------------
# inputs from an orbit record: is the record several circuits of a shorter orbit?
# ------------------------------------------------------------------------------------------------
def cover_of_record(orb, omega):
    """K and m of the primitive orbit (frozen_candidates_v2.md section 2.4), by a calculation that
    differs from experiments/105_refine_geometry/g06_primitive.py: the monodromy matrix of one
    circuit is diagonalised itself, and its eigenvalue is matched to the record's mode through the
    eigenvector.

    For K = 2 .. K_MAX: state and linearised flow at T / K; the rotation angle a that best brings
    the scaled state back (least squares over the six scaled complex coordinates); mismatch =
    largest |q difference| / ell or |v difference| / u. K = the largest value with a mismatch
    below K_TOL (1 if none). For that K: M' = R(-a) Phi(T / K); for each mode j of the record
    (eigenvector v_j of M = R(-theta) Phi(T)) the eigenvalue mu' of M' whose eigenvector is most
    nearly parallel to v_j; omega'_j = arg(mu') / (2 pi) in [0, 1); m_j = round(K omega'_j - omega_j).
    Returns a dict: K, m, omega_prim, mismatch {K: value}, angle_defect, alignment."""
    from rfi import dynamics as dyn
    masses = np.asarray(orb["masses"], dtype=float)
    x0 = np.asarray(orb["state0"], dtype=float)
    T, theta = float(orb["period"]), float(orb.get("relative_rotation") or 0.0)
    scale = np.concatenate([np.full(6, float(orb["ell"])), np.full(6, float(orb["u"]))])
    fracs = sorted({1.0 / k for k in range(1, K_MAX + 1)})
    ta = dyn.integrator(2, 1, 0, TOL)
    ta.time = 0.0
    ta.pars[:] = masses
    ta.state[:12] = x0
    ta.state[12:] = np.eye(12).ravel()
    sol = np.asarray(ta.propagate_grid(np.array([0.0] + fracs) * T)[-1])[1:]
    by_k = {int(round(1.0 / f)): (row[:12], row[12:].reshape(12, 12)) for f, row in zip(fracs, sol)}
    z0 = (x0 / scale).reshape(6, 2) @ np.array([1.0, 1j])
    out = {"K": 1, "m": [0, 0], "omega_prim": [float(omega[0]), float(omega[1])], "mismatch": {}, "angle_defect": 0.0,
           "alignment": 1.0, "rotation": theta}
    accepted = None
    for k in range(2, K_MAX + 1):
        xk, pk = by_k[k]
        zk = (xk / scale).reshape(6, 2) @ np.array([1.0, 1j])
        a = float(np.angle(np.vdot(z0, zk)))
        mis = float(np.abs((dyn.rotation_matrix(-a, 2) @ xk - x0) / scale).max())
        out["mismatch"][k] = mis
        if mis < K_TOL:
            accepted = (k, a, pk)
    if accepted is None:
        return out
    k, a, pk = accepted
    M = dyn.rotation_matrix(-theta, 2) @ by_k[1][1]
    ev, vec = np.linalg.eig(M)
    Mp = dyn.rotation_matrix(-a, 2) @ pk
    evp, vecp = np.linalg.eig(Mp)
    free, m, om_p, defect, align = list(range(12)), [], [], 0.0, 1.0
    for j in range(2):
        i = min(free, key=lambda n: abs(ev[n] - np.exp(2j * math.pi * float(omega[j]))))
        free.remove(i)
        v = vec[:, i] / np.linalg.norm(vec[:, i])
        overlap = np.abs(np.conj(vecp / np.linalg.norm(vecp, axis=0)[None, :]).T @ v)
        ip = int(np.argmax(overlap))
        wj = (float(np.angle(evp[ip])) / (2.0 * math.pi)) % 1.0
        mj = int(round(k * wj - float(omega[j])))
        defect = max(defect, abs(k * wj - float(omega[j]) - mj))
        align = min(align, float(overlap[ip]))
        m.append(mj)
        om_p.append(wj)
    out.update(K=int(k), m=m, omega_prim=om_p, angle_defect=float(defect), alignment=align, rotation=a)
    return out


# ------------------------------------------------------------------------------------------------
# inputs from an orbit record: the normalising change of variables and h3_max
# ------------------------------------------------------------------------------------------------
def _symmetrise(t):
    """Average of a tensor over the permutations of all its indices except the leading one."""
    n = t.ndim - 1
    acc = np.zeros_like(t)
    for perm in itertools.permutations(range(1, n + 1)):
        acc = acc + np.transpose(t, (0,) + perm)
    return acc / math.factorial(n)


def _compose3(F, G):
    """Coefficients up to degree 3 of F(G(w)) for polynomial maps without constant term, each
    given as (A1, A2, A3) with A2, A3 symmetric in their lower indices."""
    F1, F2, F3 = F
    G1, G2, G3 = G
    H1 = F1 @ G1
    H2 = np.einsum("ca,aij->cij", F1, G2) + np.einsum("cab,ai,bj->cij", F2, G1, G1)
    H3 = (np.einsum("ca,aijk->cijk", F1, G3) + 2.0 * np.einsum("cab,ai,bjk->cijk", F2, G1, G2)
          + np.einsum("cabd,ai,bj,dk->cijk", F3, G1, G1, G1))
    return H1, _symmetrise(H2), _symmetrise(H3)


def _vector_of(comp, idx):
    """Resonance vector of a monomial: +e_m for each index z_m, -e_m for each conj z_m, minus the
    same for the component. Index 2m is z_m, 2m + 1 its conjugate."""
    k = [0, 0]
    for i in idx:
        k[i // 2] += 1 if i % 2 == 0 else -1
    k[comp // 2] -= 1 if comp % 2 == 0 else -1
    return tuple(k)


def normalising_map(P1, P2, P3, JS):
    """The change of variables u = w + H2 ww + H3 www that turns the map s -> P1 s + P2 ss + P3 sss
    (symplectic for the constant form JS, elliptic) into a twist up to degree 3, and the largest
    monomial coefficients of its quadratic and cubic parts.

    Eigen-coordinates: mu_j = exp(2 pi i omega_j), Im mu_j > 0, omega_1 <= omega_2; eigenvectors v_j
    scaled to |Omega(Re v_j, Im v_j)| = 1/2; s = 2 Re(v_1 z_1 + v_2 z_2); u = (z_1, conj z_1, z_2,
    conj z_2). Quadratic step: H2[c, i, k] = B[c, i, k] / (lam_i lam_k - lam_c), every term. The
    cubic part of the map after that step is obtained here by composing the three polynomial maps
    (inverse change, map, change) and reading off degree 3; the 8 monomials whose resonance vector
    is (0, 0) stay, the other 72 are divided by lam_i lam_j lam_k - lam_c (no threshold on the
    divisor). h2_max, h3_max: the largest modulus of a monomial coefficient (multiplicity x entry).
    Returns a dict with omega, sigma, tau (the twist matrix read from the 8 monomials that stay;
    the registered tau is the stored one of rfi.normal_form.analyse, this one is a check), h2_max,
    h3_max, quadratic_left (size of what the quadratic step leaves, a check), terms3 (one dict per
    cubic monomial: comp, idx, k, h, divisor)."""
    P1, P2, P3, JS = (np.asarray(a, dtype=float) for a in (P1, P2, P3, JS))
    ev, EV = np.linalg.eig(P1)
    upper = sorted((i for i in range(4) if ev[i].imag > 0), key=lambda i: np.angle(ev[i]))
    if len(upper) != 2 or max(abs(abs(e) - 1.0) for e in ev) > 1e-6:
        raise ValueError("not elliptic")
    cols, sigma, lam = [], [], []
    for i in upper:
        v = EV[:, i]
        om = float(v.real @ JS @ v.imag)
        if om == 0.0:
            raise ValueError("degenerate eigenvector")
        v = v / math.sqrt(2.0 * abs(om))
        cols += [v, v.conj()]
        lam += [ev[i], np.conj(ev[i])]
        sigma.append(1 if om > 0 else -1)
    V = np.column_stack(cols)
    Vi = np.linalg.inv(V)
    lam = np.array(lam)
    L = np.diag(lam)
    B = _symmetrise(np.einsum("ca,aij,ik,jl->ckl", Vi, P2, V, V))
    C = _symmetrise(np.einsum("ca,aijm,ik,jl,mn->ckln", Vi, P3, V, V, V))
    H2 = B / (lam[None, :, None] * lam[None, None, :] - lam[:, None, None])
    eye = np.eye(4, dtype=complex)
    zero3 = np.zeros((4, 4, 4, 4), dtype=complex)
    change = (eye, H2, zero3)                                         # w -> u = w + H2 ww
    # inverse of the change up to degree 3: u -> w = u - H2 uu + 2 H2(u, H2 uu)
    inverse = (eye, -H2, _symmetrise(2.0 * np.einsum("cab,bjk->cajk", H2, H2)))
    new1, new2, new3 = _compose3(inverse, _compose3((L, B, C), change))
    terms3 = []
    for comp in range(4):
        for idx in itertools.combinations_with_replacement(range(4), 3):
            k = _vector_of(comp, idx)
            if k == (0, 0):
                continue
            mult = len(set(itertools.permutations(idx)))
            div = lam[idx[0]] * lam[idx[1]] * lam[idx[2]] - lam[comp]
            coef = mult * new3[(comp,) + idx]
            h = float(abs(coef) / abs(div)) if abs(div) > 0 else math.inf
            terms3.append({"comp": comp, "idx": idx, "k": k if (k[0] > 0 or (k[0] == 0 and k[1] > 0)) else (-k[0], -k[1]),
                           "h": h, "divisor": float(abs(div))})
    h2 = max((1.0 if i == k else 2.0) * abs(H2[c, i, k]) for c in range(4) for i in range(4) for k in range(i, 4))
    # the 8 monomials that stay are the twist: z_j -> mu_j z_j (1 + sum_l d_jl |z_l|^2), tau_jl = sigma_l Im d_jl / (4 pi^2)
    tau = np.zeros((2, 2))
    for j in range(2):
        for l in range(2):
            d_jl = (3.0 if l == j else 6.0) * new3[2 * j, 2 * j, 2 * l, 2 * l + 1] / lam[2 * j]
            tau[j, l] = sigma[l] * d_jl.imag / (4.0 * math.pi ** 2)
    return {"omega": [float(np.angle(ev[i]) / (2.0 * math.pi)) for i in upper], "sigma": sigma, "tau": 0.5 * (tau + tau.T),
            "h2_max": float(h2), "h3_max": max(t["h"] for t in terms3),
            "quadratic_left": float(np.abs(new2).max()), "linear_error": float(np.abs(new1 - L).max()), "terms3": terms3}


def h3_max_of_record(state0, masses, period, relative_rotation=0.0, start_shift: float = 0.0, do_refine: bool = True,
                     tol: float = NF_TOLS[-1]):
    """h3_max as the frozen preparation stores it (rfi.normal_form.analyse): the starting state of
    the record in the reduced canonical coordinates of rfi.normal_form (positions relative to body
    3), refined as a fixed point of the return map, the order-3 return map on the default section
    at that point (tolerance 1e-18), then normalising_map. start_shift moves the starting point
    along the orbit by that fraction of the period beforehand (the frozen preparation uses 0, or
    the shift chosen by analyse_multi when its opening pass is ill-conditioned).
    Returns the dict of normalising_map."""
    from rfi import normal_form as nf
    masses = [float(v) for v in masses]
    x = nf.to_reduced(np.asarray(state0, dtype=float), masses)
    T, theta = float(period), float(relative_rotation)
    if start_shift:
        x = nf.flow(x, masses, start_shift * T, tol)
    if do_refine:
        x, T, theta, _ = nf.refine(x, masses, T, theta, tol, section=None)
    jet = nf.reduced_map_jet(nf.Frame(x, masses, None), T, theta, tol)
    return normalising_map(jet["P1"], jet["P2"], jet["P3"], jet["JS"])
