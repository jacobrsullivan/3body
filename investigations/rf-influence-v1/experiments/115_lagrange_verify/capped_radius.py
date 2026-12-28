"""Experiment 115: the capped radius as this experiment would freeze it. DEVELOPMENT PHASE; nothing
here is frozen (the protocol freezes, not this file).

    rho_capped = min(R, C_E / E_lin)

R       a candidate radius of results/106_refine_judge/frozen_candidates.md (rho_geo for the
        proposed primary), unchanged.
E_lin   the linear-order excursion of the shape per unit displacement, in units of the orbit's
        mass-weighted size ell, reached by half of the fixed cloud of rays of rho_geo. From the
        orbit alone; no neighbour is used. Exact definition below.
C_E     1.41: the one tuned number. Tuned on the 24 orbits of the tuning half of the Lagrange
        development set (experiment 113) so that the median of log10(measured rho_50 /
        min(rho_geo, C_E / E_lin)) is 0 there (bisection gives 1.41005; v04_attack.py, key
        C_constant). It replaces the 1.585 of experiment 113, which belongs to a version of E_lin
        whose value depended on rounding for 26 of 55 orbits (v05_checks.py, part a).

Definition of E_lin (every step is in v_lib.linear_frame and v_lib.E_lin; fixed numbers in capitals)
 1. Phases. The G = 2,048 phases phi_g equally spaced in the stretched time of experiment 101
    (ds = dt / g, g = (sum over pairs of r_ij^-2)^(-3/4), from N_FINE = 32,768 equal time steps),
    starting at the record's starting state; phase weights w_g proportional to g at the phase,
    normalised to sum 1. X(phi_g): state; Phi(phi_g): linearised flow from the start (tolerance
    1e-18 of rfi.dynamics.integrator).
 2. Modes. M = R(-theta) Phi(T). For j = 1 then j = 2: v_j = the eigenvector of M whose eigenvalue
    is nearest to exp(2 pi i omega_j) among those not yet taken, scaled so that
    |Omega(Re v_j, Im v_j)| = 1/2, Omega(a, b) = sum_i m_i (a_q,i . b_v,i - a_v,i . b_q,i).
 3. Mode projections c_j(phi_g) = B(phi_g)^T Jhat Phi(phi_g) v_j with B the frozen basis of the
    reduced normal space (rfi.neighbourhood.normal_basis), as in frozen_candidates.md section 1.
 4. Cloud. The rays of rho_geo: the 128 directions xi_d (rows of
    numpy.random.default_rng([20261228, 1]).standard_normal((128, 4)), normalised) at every second
    phase; ray (g, d) has the linear-order mode amplitudes a_j = |xi_d . c_j(phi_g)| per unit
    distance and the weight w_g (normalised over the rays).
 5. Shape functional. On every phase (EVAL_STEP = 1): S = d(r12, r13, r23) / d(state) / ell
    (3 x 12) and the tangent of the reference shape curve t = S f(X), f the right-hand side of the
    equations of motion. A phase with |t| < TANGENT_FLOOR = 1e-6 times the largest |t| over the
    evaluated phases is a turning point of the shape curve and is LEFT OUT (there the direction of
    t is rounding error; the functional is continuous on both sides of such a phase, so nothing is
    lost on a dense grid). At every other evaluated phase and for each of N_ANGLE = 180 unit
    vectors n_k = cos(alpha_k) e_1 + sin(alpha_k) e_2, alpha_k = pi (k + 1/2) / 180, with
    e_1 = (t x b) / |t x b| (b = (1, 0, 0), or (0, 1, 0) when |t_x| >= 0.9 |t|) and e_2 = t x e_1
    / |t|: the point (h_1, h_2) = (|n_k . S Phi v_1|, |n_k . S Phi v_2|).
 6. A ray's excursion. A = 2 x the largest a_1 h_1 + a_2 h_2 over all points of step 5: the
    largest linear-order distance of the neighbour's shape from the reference shape curve over all
    times, per unit distance rho.
 7. E_lin = the value of A that rays of weight 1/2 reach or exceed (the rule of step 4 of rho_geo:
    rays sorted by decreasing A with a stable sort, earliest position at which the cumulated weight
    reaches 1/2 x (1 - 1e-12)).

Ties and undefined cases
 - R equal to C_E / E_lin: the common value; "the cap binds" means R > C_E / E_lin (strictly).
 - Maxima and the weighted level need no tie rule (a value, not an index, is returned).
 - R is NaN (the base radius abstains): NaN, abstain; counted with the base radius.
 - R is +infinity ("no limit found" of rho_geo): the result is C_E / E_lin; the orbit is counted
   and reported apart, as frozen_candidates.md asks for an infinite rho_geo. 0 of 362 development
   orbits.
 - E_lin undefined (returned as NaN; then rho_capped is NaN: abstain and count):
     * the orbit is a relative equilibrium (no evaluated phase has |t| > 0, or the record is
       marked rigid): the shape curve is a point and "orthogonal to the tangent" has no meaning;
     * every evaluated phase is a turning point by the rule of step 5 (cannot happen unless the
       largest |t| is 0);
     * an eigenvalue of M is farther than EIG_TOL = 1e-4 from exp(2 pi i omega_j) (the stored
       angles do not belong to this record; largest miss on the 362 development orbits: 2.2e-7);
     * the reduced normal space is not 4-dimensional (v_lib.linear_frame raises), a non-finite
       input, or E_lin <= 0.
   0 of 362 development orbits.
 - More than TURN_MAX = 8 of the 2,048 evaluated phases are turning points: the value is returned
   but the orbit is counted and reported apart (largest count on the 362 development orbits: 2).
 - C_E must be positive and finite (ValueError otherwise).
"""
from __future__ import annotations

import math

import numpy as np

C_E = 1.41
EVAL_STEP = 1                 # every phase: a coarser grid is not converged for long orbits (v07_convergence.py)
N_ANGLE = 180
TANGENT_FLOOR = 1e-6          # used inside v_lib.linear_frame (the constant 1e-6 there)
EIG_TOL = 1e-4               # largest miss on the 362 development orbits: 2.2e-7
TURN_MAX = 8


def E_lin_of_orbit(orb, omega):
    """E_lin of one planar orbit from its record `orb` (the dict of a prep.jsonl row: state0,
    masses, period, relative_rotation, ell, u) and its two stored stability angles.
    Returns (E_lin, info); E_lin is NaN in the undefined cases listed in the module text."""
    import v_lib as V
    info = {"turning_points": None, "eig_miss": None, "report_apart": False, "reason": ""}
    try:
        om = [float(omega[0]), float(omega[1])]
    except Exception:
        info["reason"] = "omega is not two numbers"
        return math.nan, info
    if not all(math.isfinite(x) for x in om) or orb.get("rigid"):
        info["reason"] = "non-finite angle" if not orb.get("rigid") else "relative equilibrium"
        return math.nan, info
    fr = V.linear_frame(orb, om, eval_step=EVAL_STEP, n_angle=N_ANGLE)
    info["turning_points"], info["eig_miss"] = fr["n_degenerate_phases"], fr["eig_miss"]
    if fr["eig_miss"] > EIG_TOL:
        info["reason"] = "the stored angles are not eigenvalue angles of this record"
        return math.nan, info
    if fr["n_degenerate_phases"] >= fr["n_eval_phases"] or not np.isfinite(fr["tangent_norm_ratio_min"]):
        info["reason"] = "relative equilibrium"
        return math.nan, info
    e = V.E_lin(fr["c"], fr["w"], fr["pts_perp"])
    if not math.isfinite(e) or e <= 0.0:
        info["reason"] = "E_lin is not a positive finite number"
        return math.nan, info
    info["report_apart"] = fr["n_degenerate_phases"] > TURN_MAX
    return float(e), info


def rho_capped(radius, e_lin, c_e=C_E):
    """min(radius, c_e / e_lin) with the undefined cases of the module text."""
    c_e = float(c_e)
    if not (math.isfinite(c_e) and c_e > 0.0):
        raise ValueError("c_e must be a positive finite number")
    if radius is None or e_lin is None:
        return math.nan
    radius, e_lin = float(radius), float(e_lin)
    if math.isnan(radius) or radius < 0.0:
        return math.nan
    if not math.isfinite(e_lin) or e_lin <= 0.0:
        return math.nan
    return min(radius, c_e / e_lin)


def cap_binds(radius, e_lin, c_e=C_E):
    """True when the cap gives the radius (strictly smaller than the base radius)."""
    r = rho_capped(radius, e_lin, c_e)
    return bool(not math.isnan(r) and r < float(radius))


def predict_regular(rho, radius, e_lin, linearly_stable=True, in_scope=True, c_e=C_E):
    """The yes/no rule: True ('regular at distance rho over the horizon'), False, or None (abstain).
    A linearly unstable orbit gets False. A tie rho == rho_capped counts as True."""
    if not in_scope:
        return None
    if not linearly_stable:
        return False
    r = rho_capped(radius, e_lin, c_e)
    if math.isnan(r):
        return None
    return bool(float(rho) <= r)
