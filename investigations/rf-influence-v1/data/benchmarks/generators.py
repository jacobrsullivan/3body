"""Analytic and literature benchmark orbits with independently known stability.

Source name: "benchmarks". Units: G = 1. Planar (dim = 2). Nothing is downloaded: the orbits
are built from closed-form constructions or from literature starting values (see PROVENANCE.md
for every literature value, its exact citation and its evidence tag, and MANIFEST.json for the
list of literature sources).

Record layout (the campaign format, same as data/liliao_*/loader.py)
---------------------------------------------------------------------
id                 str
source             "benchmarks"
dim                2
masses             [m1, m2, m3]
q0, v0             3 x 2 nested lists, centre-of-mass frame, zero total momentum
period             float. Full period T; for relative periodic orbits the relative period.
relative_rotation  float, radians: z(T) = R(+relative_rotation) z(0), counter-clockwise about
                   the centre of mass. 0.0 for inertially periodic orbits.
ic_strings         dict of decimal strings sufficient to rebuild the state ("convention" names
                   the parametrisation); {} for closed-form constructions with float inputs.
given              dict: construction, exact period formula, mass parameters, and the
                   independently known stability verdict with its evidence level.

Evidence levels used inside ``given`` (PROVENANCE.md explains the tags)
  "closed_form"        a classical closed-form result (cited), re-checked by validate.py
  "theorem"            a published theorem read in full text ([FT])
  "literature_numeric" a published numerical value ([FT] / [ABS] / [MEM] as stated)
  "computed_here"      computed by this package; NOT a literature value

Functions
---------
lagrange(masses, e=0, a=1)           equilateral homographic solution (circular or elliptic)
lagrange_essential_matrix(beta, e)   4-D essential monodromy matrix (numerical)
lagrange_elliptic_class(beta, e)     EE / EH / HH / CS at (beta, e) (numerical)
lagrange_collision_curve(e)          closed-form multiplier-collision locus (2026 preprint)
masses_for_beta(beta, shape)         mass triples with a prescribed beta
euler(masses, middle=1, e=0, a=1)    collinear homographic solution
figure_eight(refined=False)          Simo's 8-digit values, or the Newton-refined state
figure_eight_one_mass(m3)            NOT a generator of orbits: literature interval only
hierarchical(masses, a_in, a_out)    circular binary + distant third body (relative periodic)
load()                               the default benchmark set (list of records)

Only numpy and scipy are needed, except hierarchical(..., refine=True), which uses heyoka
through flow.py. figure_eight(refined=True) returns the 17-digit values stored in
figure8_refined.json, which validate.py re-derives on every run.
"""
from __future__ import annotations

import math
import os
import sys
from typing import Dict, List, Optional, Sequence

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

SOURCE = "benchmarks"


# --------------------------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------------------------
def _fmt(x: float) -> str:
    return repr(float(x))


def _mass_tag(masses) -> str:
    return "_".join(f"{m:g}" for m in masses)


def _com_frame(masses, q, v):
    m = np.asarray(masses, float)
    q = np.asarray(q, float)
    v = np.asarray(v, float)
    q = q - (m @ q) / m.sum()
    v = v - (m @ v) / m.sum()
    return q, v


def _record(rid, masses, q0, v0, period, rot, ic_strings, given) -> Dict:
    q0, v0 = _com_frame(masses, q0, v0)
    return {
        "id": rid,
        "source": SOURCE,
        "dim": 2,
        "masses": [float(m) for m in masses],
        "q0": q0.tolist(),
        "v0": v0.tolist(),
        "period": float(period),
        "relative_rotation": float(rot),
        "ic_strings": ic_strings,
        "given": given,
    }


# --------------------------------------------------------------------------------------------
# (1) Lagrange equilateral solutions
# --------------------------------------------------------------------------------------------
def beta_lagrange(masses) -> float:
    """Mass parameter beta = 27 (m1 m2 + m2 m3 + m3 m1) / (m1 + m2 + m3)^2, in (0, 9]."""
    m1, m2, m3 = masses
    return 27.0 * (m1 * m2 + m2 * m3 + m3 * m1) / (m1 + m2 + m3) ** 2


def routh_exponents(beta: float) -> List[complex]:
    """The four non-trivial characteristic exponents of the CIRCULAR Lagrange solution in units
    of the angular velocity omega: roots of s^4 + s^2 + beta/4 = 0, i.e.
    s^2 = (-1 +- sqrt(1 - beta)) / 2 (Gascheau 1843, Routh 1875). All four are purely imaginary
    and distinct iff 0 < beta < 1."""
    d = np.sqrt(complex(1.0 - beta))
    out = []
    for sgn in (+1, -1):
        s = np.sqrt((-1.0 + sgn * d) / 2.0)
        out += [complex(s), complex(-s)]
    return out


def lagrange_essential_matrix(beta: float, e: float, rtol: float = 1e-12) -> np.ndarray:
    """gamma_{beta,e}(2 pi): monodromy matrix of the 4-D "essential part" of the linearised
    elliptic Lagrange solution (Meyer & Schmidt 2005), integrated here from the system exactly
    as printed in Hu, Long & Sun 2014, eqs. (2.17)-(2.19); independent variable = true anomaly.
    This is a NUMERICAL evaluation (scipy DOP853), not a closed form."""
    from scipy.integrate import solve_ivp

    s = math.sqrt(9.0 - beta)
    jmat = np.block([[np.zeros((2, 2)), -np.eye(2)], [np.eye(2), np.zeros((2, 2))]])

    def rhs(t, y):
        c = e * math.cos(t)
        d = 2.0 * (1.0 + c)
        b = np.array([[1.0, 0.0, 0.0, 1.0],
                      [0.0, 1.0, -1.0, 0.0],
                      [0.0, -1.0, (2.0 * c - 1.0 - s) / d, 0.0],
                      [1.0, 0.0, 0.0, (2.0 * c - 1.0 + s) / d]])
        return (jmat @ b @ y.reshape(4, 4)).ravel()

    sol = solve_ivp(rhs, [0.0, 2.0 * math.pi], np.eye(4).ravel(), method="DOP853",
                    rtol=rtol, atol=1e-14)
    return sol.y[:, -1].reshape(4, 4)


def lagrange_elliptic_class(beta: float, e: float):
    """EE / EH / HH / CS class of the elliptic Lagrange solution at (beta, e), COMPUTED HERE
    from lagrange_essential_matrix. Returns (class, details)."""
    from flow import classify_sp4

    return classify_sp4(lagrange_essential_matrix(beta, e))


_LAGRANGE_LITERATURE = (
    "Linear stability depends only on (beta, e). Closed form exists only at e = 0 "
    "(Gascheau 1843 / Routh 1875: linearly stable iff beta < 1; the -1 resonance sits at "
    "beta = 3/4). For e > 0 the published results are: (a) perturbative, e small: two "
    "period-doubling curves leave (3/4, 0) with slopes d beta/d e = -sqrt(33)/4 and "
    "+sqrt(33)/4, bounding an elliptic-hyperbolic (unstable) tongue, and a Krein-collision "
    "curve leaves (1, 0), even in e (Roberts 2002; Meyer & Schmidt 2005; Martinez, Sama & Simo "
    "2006; Hu, Long & Sun 2014 Prop. 7.4, Thm 1.6); (b) global and rigorous but qualitative: "
    "three curves Gamma_s <= Gamma_m <= Gamma_k, each a graph beta(e) over e in [0, 1), all "
    "tending to (0, 1) as e -> 1; linearly stable (EE) for 0 < beta < beta_s(e) and for "
    "beta_m(e) < beta < beta_k(e); elliptic-hyperbolic for beta_s < beta < beta_m; hyperbolic "
    "(no multiplier on the unit circle) for beta > beta_k (Hu, Long & Sun 2014, Thm 1.2); "
    "(c) the actual location of the curves for general e is known ONLY as a numerically "
    "computed chart (Martinez, Sama & Simo 2006, Fig. 5), with one published landmark: the "
    "point where four domains meet, approximately (beta, e) = (1.2091, 0.3145); (d) a "
    "November 2026 preprint (Wang & Zhou, arXiv:2611.21172, not yet refereed) gives a closed "
    "form for the locus where the two multiplier pairs collide, beta = 5 + e^2 -+ 2 sqrt(2 "
    "(1 - e^2)(2 + e^2)); validate.py confirms numerically that its lower branch is the "
    "Krein-collision curve beta_k(e) up to the four-domain point (e < 0.3145) and the CS/HH "
    "boundary beyond it. No closed form is published for the period-doubling curves "
    "beta_s(e) and beta_m(e) (only their common starting point 3/4, their slopes there, and "
    "a lower bound for beta_m in the same preprint)."
)


def lagrange_collision_curve(e: float, branch: int = -1) -> float:
    """beta = 5 + e^2 +- 2 sqrt(2 (1 - e^2)(2 + e^2)): locus where the two pairs of non-trivial
    multipliers of the elliptic Lagrange solution coincide (discriminant of the stability-index
    quadratic = 0). Source: Wang & Zhou, arXiv:2611.21172v1 (16 Nov 2026), Theorem 1.1, stated
    there as the HH/CS boundary; PREPRINT, checked numerically by validate.py (section D7).
    branch = -1 gives the curve through (1, 0); branch = +1 the one through (9, 0)."""
    return 5.0 + e * e + branch * 2.0 * math.sqrt(2.0 * (1.0 - e * e) * (2.0 + e * e))


def lagrange(masses: Sequence[float], e: float = 0.0, a: float = 1.0,
             rid: Optional[str] = None, classify: bool = True) -> Dict:
    """Lagrange equilateral homographic solution, started at pericentre.

    Construction. The bodies sit at the vertices of an equilateral triangle of side r(t); every
    mutual separation vector obeys the Kepler equation r'' = -M r / |r|^3 with M = m1+m2+m3.
    Here the side follows a Kepler ellipse of semi-major axis ``a`` and eccentricity ``e``:
    at t = 0 the side is a (1 - e), the triangle is (0,0), (r,0), (r/2, r sqrt(3)/2) shifted
    to the centre of mass (bodies 1, 2, 3 counter-clockwise), and each velocity is
    omega_p * z-hat x q_i with omega_p = sqrt(M a (1 - e^2)) / (a (1 - e))^2.
    Exact period (inertial frame, any e in [0, 1)): T = 2 pi sqrt(a^3 / M).
    """
    if not 0.0 <= e < 0.95:
        raise ValueError("eccentricity must be in [0, 0.95)")
    m = [float(x) for x in masses]
    mt = sum(m)
    r = a * (1.0 - e)
    q = np.array([[0.0, 0.0], [r, 0.0], [0.5 * r, 0.5 * math.sqrt(3.0) * r]])
    q, _ = _com_frame(m, q, np.zeros((3, 2)))
    om_p = math.sqrt(mt * a * (1.0 - e * e)) / r ** 2
    v = om_p * np.column_stack([-q[:, 1], q[:, 0]])
    period = 2.0 * math.pi * math.sqrt(a ** 3 / mt)
    beta = beta_lagrange(m)
    given = {
        "family": "lagrange",
        "construction": "equilateral triangle of side a(1-e) at pericentre, rigid rotation rate "
                        "omega_p = sqrt(M a (1-e^2)) / (a (1-e))^2; see generators.lagrange",
        "eccentricity": float(e),
        "semi_major_axis_of_side": float(a),
        "mean_motion": math.sqrt(mt / a ** 3),
        "period_exact": "2*pi*sqrt(a**3/(m1+m2+m3))",
        "periodic_in_inertial_frame": True,
        "beta": beta,
        "beta_definition": "27*(m1*m2+m2*m3+m3*m1)/(m1+m2+m3)**2",
        "stability_circular_routh": {
            "applies_to_this_record": bool(e == 0.0),
            "criterion": "linearly stable iff beta < 1 (Gascheau 1843; Routh 1875)",
            "beta_lt_1": bool(beta < 1.0),
            "nontrivial_exponents_over_omega": [[c.real, c.imag] for c in routh_exponents(beta)],
            "exponent_equation": "s**4 + s**2 + beta/4 = 0 (units of omega)",
            "evidence": "closed_form",
        },
        "stability_elliptic_literature": _LAGRANGE_LITERATURE,
    }
    if e == 0.0:
        given["relative_equilibrium"] = True
        given["linearly_stable_expected"] = bool(beta < 1.0)
        # beta = 9 (equal masses): Im s = 1 exactly, so the complex quadruple of multipliers
        # degenerates to a double real positive pair exp(+-pi sqrt(2)) (edge of CS and HH).
        given["stability_class_expected"] = ("EE" if beta < 1.0 else "boundary" if beta == 1.0
                                             else "CS" if beta < 9.0 - 1e-12 else "CS/HH edge")
        given["verdict_evidence"] = "closed_form"
    elif classify:
        cls, det = lagrange_elliptic_class(beta, e)
        given["linearly_stable_expected"] = bool(cls == "EE")
        given["stability_class_expected"] = cls
        given["stability_class_details"] = {"stability_indices_rho": [str(x) for x in det["rho"]],
                                            "discriminant": det["disc"], "margin": det["margin"],
                                            "near_boundary": det["boundary"]}
        given["verdict_evidence"] = (
            "computed_here: class of the 4-D essential monodromy matrix (system printed in Hu, "
            "Long & Sun 2014 eq. 2.19) integrated numerically; consistent with the published "
            "qualitative theorem, but the numerical location of the boundaries is not a "
            "closed-form literature value")
    rid = rid or f"bench-lagrange-e{e:g}-m{_mass_tag(m)}"
    return _record(rid, m, q, v, period, 0.0, {}, given)


def masses_for_beta(beta: float, shape: str = "two_equal_small") -> List[float]:
    """Mass triples with a prescribed beta, m1 = 1, for two different mass shapes:
      "two_equal_small":  (1, x, x)        "restricted_like": (1, x, x/100)
    x is the smaller positive root of the quadratic 27 (m1m2+m2m3+m3m1) = beta M^2."""
    if shape == "two_equal_small":
        # 27 (2x + x^2) = beta (1 + 2x)^2
        qa, qb, qc = 27.0 - 4.0 * beta, 54.0 - 4.0 * beta, -beta
        k = 1.0
    elif shape == "restricted_like":
        k = 0.01
        # 27 (x + k x + k x^2) = beta (1 + (1+k) x)^2
        qa = 27.0 * k - beta * (1 + k) ** 2
        qb = 27.0 * (1 + k) - 2.0 * beta * (1 + k)
        qc = -beta
    else:
        raise ValueError(shape)
    disc = qb * qb - 4 * qa * qc
    x = (-qb + math.sqrt(disc)) / (2 * qa) if qa > 0 else min(
        r for r in ((-qb + math.sqrt(disc)) / (2 * qa), (-qb - math.sqrt(disc)) / (2 * qa)) if r > 0)
    return [1.0, x, k * x]


# --------------------------------------------------------------------------------------------
# (2) Euler collinear solutions
# --------------------------------------------------------------------------------------------
def euler_quintic_coefficients(m_left: float, m_mid: float, m_right: float) -> List[float]:
    """Coefficients (highest degree first) of Euler's quintic for rho = r_mid,right / r_left,mid:
    (mL+mM) rho^5 + (3mL+2mM) rho^4 + (3mL+mM) rho^3 - (mM+3mR) rho^2 - (2mM+3mR) rho - (mM+mR)."""
    ml, mm, mr = m_left, m_mid, m_right
    return [ml + mm, 3 * ml + 2 * mm, 3 * ml + mm, -(mm + 3 * mr), -(2 * mm + 3 * mr), -(mm + mr)]


def euler_ratio(m_left: float, m_mid: float, m_right: float) -> float:
    """The unique positive root rho of Euler's quintic (one sign change: Descartes), polished
    by Newton iteration."""
    c = euler_quintic_coefficients(m_left, m_mid, m_right)
    roots = np.roots(c)
    rho = float(max(r.real for r in roots if abs(r.imag) < 1e-9 and r.real > 0))
    p, dp = np.poly1d(c), np.poly1d(c).deriv()
    for _ in range(4):
        rho -= p(rho) / dp(rho)
    return float(rho)


def euler_beta(m_left: float, m_mid: float, m_right: float) -> float:
    """Mass parameter of the collinear solution as defined in Zhou & Long 2017, eq. (1.4), with
    total mass normalised to 1 there: with x = r_left,mid / r_mid,right (their x = 1 / rho for
    their body order q1, q2, q3 on a line with q2 in the middle),
    beta = [m1 (3x^2+3x+1) + m3 x^2 (x^2+3x+3)] / [x^2 + m2 ((x+1)^2 (x^2+1) - x^2)], in [0, 7]."""
    mt = m_left + m_mid + m_right
    m1, m2, m3 = m_left / mt, m_mid / mt, m_right / mt
    x = 1.0 / euler_ratio(m_left, m_mid, m_right)
    return (m1 * (3 * x * x + 3 * x + 1) + m3 * x * x * (x * x + 3 * x + 3)) / (
        x * x + m2 * ((x + 1) ** 2 * (x * x + 1) - x * x))


def euler_exponents(beta: float) -> List[complex]:
    """Non-trivial characteristic exponents of the CIRCULAR Euler solution in units of omega:
    eigenvalues of J B with B the constant matrix of Zhou & Long 2017 eq. (2.35) at e = 0;
    equivalently the roots of s^4 + (1 - beta) s^2 - beta (2 beta + 3) = 0. For every beta > 0
    one root pair is real (+-), so the solution is linearly unstable for all positive masses."""
    disc = np.sqrt(complex((1.0 - beta) ** 2 + 4.0 * beta * (2.0 * beta + 3.0)))
    out = []
    for sgn in (+1, -1):
        s = np.sqrt((-(1.0 - beta) + sgn * disc) / 2.0)
        out += [complex(s), complex(-s)]
    return out


def euler_essential_matrix(beta: float, e: float, rtol: float = 1e-12) -> np.ndarray:
    """Monodromy matrix of the 4-D essential part of the linearised elliptic Euler solution,
    integrated numerically from the system printed in Zhou & Long 2017, eqs. (2.33)-(2.35)
    (independent variable = true anomaly). NUMERICAL evaluation, not a closed form."""
    from scipy.integrate import solve_ivp

    jmat = np.block([[np.zeros((2, 2)), -np.eye(2)], [np.eye(2), np.zeros((2, 2))]])

    def rhs(t, y):
        c = e * math.cos(t)
        b = np.array([[1.0, 0.0, 0.0, 1.0],
                      [0.0, 1.0, -1.0, 0.0],
                      [0.0, -1.0, (-2.0 * beta - 2.0 + c) / (1.0 + c), 0.0],
                      [1.0, 0.0, 0.0, (beta + 1.0 + c) / (1.0 + c)]])
        return (jmat @ b @ y.reshape(4, 4)).ravel()

    sol = solve_ivp(rhs, [0.0, 2.0 * math.pi], np.eye(4).ravel(), method="DOP853",
                    rtol=rtol, atol=1e-14)
    return sol.y[:, -1].reshape(4, 4)


def euler(masses: Sequence[float], middle: int = 1, e: float = 0.0, a: float = 1.0,
          rid: Optional[str] = None) -> Dict:
    """Euler collinear homographic solution, started at pericentre on the x axis.

    ``middle`` is the 0-based index of the body between the other two; the remaining two keep
    their index order from left to right. ``a`` is the semi-major axis of the Kepler ellipse
    followed by the distance d = |q_mid - q_left|; at t = 0, d = a (1 - e).

    Construction. rho = |q_right - q_mid| / |q_mid - q_left| is the positive root of Euler's
    quintic. For a collinear central configuration every body obeys q_i'' = -lam q_i / d^3
    (centre-of-mass frame) with
        lam = (mL + mM) + mR ((1 + rho)^-2 - rho^-2),
    so d follows a Kepler orbit with gravitational parameter lam.
    Exact period (inertial frame): T = 2 pi sqrt(a^3 / lam).
    """
    if not 0.0 <= e < 0.95:
        raise ValueError("eccentricity must be in [0, 0.95)")
    m = [float(x) for x in masses]
    others = [i for i in range(3) if i != middle]
    il, im, ir = others[0], middle, others[1]
    ml, mm, mr = m[il], m[im], m[ir]
    rho = euler_ratio(ml, mm, mr)
    lam = (ml + mm) + mr * ((1.0 + rho) ** -2 - rho ** -2)
    lam_check = ((mm + mr) / rho ** 2 + ml * ((1.0 + rho) ** -2 - 1.0)) / rho
    d = a * (1.0 - e)
    q = np.zeros((3, 2))
    q[il, 0], q[im, 0], q[ir, 0] = 0.0, d, d * (1.0 + rho)
    q, _ = _com_frame(m, q, np.zeros((3, 2)))
    om_p = math.sqrt(lam * a * (1.0 - e * e)) / d ** 2
    v = om_p * np.column_stack([-q[:, 1], q[:, 0]])
    period = 2.0 * math.pi * math.sqrt(a ** 3 / lam)
    beta = euler_beta(ml, mm, mr)
    given = {
        "family": "euler",
        "order_left_mid_right": [il, im, ir],
        "construction": "collinear central configuration from Euler's quintic; rigid rotation "
                        "at pericentre; see generators.euler",
        "quintic": "(mL+mM)*rho**5 + (3*mL+2*mM)*rho**4 + (3*mL+mM)*rho**3 - (mM+3*mR)*rho**2 "
                   "- (2*mM+3*mR)*rho - (mM+mR) = 0, rho = r_mid_right/r_left_mid",
        "quintic_coefficients": euler_quintic_coefficients(ml, mm, mr),
        "rho": rho,
        "kepler_parameter_lambda": lam,
        "lambda_consistency_defect": abs(lam - lam_check),
        "eccentricity": float(e),
        "semi_major_axis_of_d": float(a),
        "period_exact": "2*pi*sqrt(a**3/lam), lam = (mL+mM) + mR*((1+rho)**-2 - rho**-2)",
        "periodic_in_inertial_frame": True,
        "relative_equilibrium": bool(e == 0.0),
        "beta_euler": beta,
        "beta_euler_definition": "Zhou & Long 2017 eq. (1.4); see generators.euler_beta",
        "nontrivial_exponents_over_omega_circular": [[c.real, c.imag] for c in euler_exponents(beta)],
        "exponent_equation_circular": "s**4 + (1-beta)*s**2 - beta*(2*beta+3) = 0 (units of omega)",
        "linearly_stable_expected": False,
        "stability_class_expected": "EH" if e == 0.0 else "EH or HH",
        "verdict_evidence": (
            "closed_form for e = 0 (classical; one real exponent pair for every beta > 0); "
            "theorem for 0 <= e < 1: Zhou & Long 2017, Thm 1.5 - the essential monodromy matrix "
            "always contains a real hyperbolic pair D(2) when beta > 0"),
    }
    rid = rid or f"bench-euler-e{e:g}-mid{middle}-m{_mass_tag(m)}"
    return _record(rid, m, q, v, period, 0.0, {}, given)


# --------------------------------------------------------------------------------------------
# (3) Figure-eight (equal masses)
# --------------------------------------------------------------------------------------------
#: Simo's starting values exactly as given in the task statement (8 decimals).
FIGURE8_SIMO = {
    "convention": "q1 = (x1, y1), q2 = -q1, q3 = (0, 0); v3 = (v3x, v3y), v1 = v2 = -v3/2; "
                  "m1 = m2 = m3 = 1",
    "x1": "0.97000436", "y1": "-0.24308753",
    "v3x": "-0.93240737", "v3y": "-0.86473146",
    "T": "6.32591398",
}

#: Newton-refined values (period held at Simo's T; same symmetric form) are stored in
#: figure8_refined.json, written by ``validate.py --write-refined``; every run of validate.py
#: re-derives them from FIGURE8_SIMO and checks that the stored strings agree.
FIGURE8_REFINED_FILE = os.path.join(_HERE, "figure8_refined.json")


def _figure8_refined_strings() -> Optional[Dict[str, str]]:
    if not os.path.exists(FIGURE8_REFINED_FILE):
        return None
    import json

    with open(FIGURE8_REFINED_FILE) as fh:
        return json.load(fh)["ic_strings"]


_FIGURE8_STABILITY = {
    "linearly_stable_expected": True,
    "stability_class_expected": "EE",
    "kam_stable_expected": True,
    "rotation_numbers_simo2002": {"nu1": "0.008422724708131", "nu2": "0.298092529004750",
                                  "meaning": "multipliers of the Poincare map on zero angular "
                                             "momentum: exp(+-2 pi i nu_j)",
                                  "evidence": "literature_numeric [FT preprint]"},
    "multipliers_kapela_simo": {"lambda_1_3": "0.99859998209203843 -+ i 0.05289684079206076",
                                "lambda_2_4": "-0.297596667518713 +- i 0.9546916902758484",
                                "torsion_determinant": "-15.3732",
                                "evidence": "theorem, computer-assisted [FT arXiv:1105.3235]"},
    "one_mass_varied": {
        "statement": "with m1 = m2, the figure-eight stays linearly stable only while m3 lies "
                     "in a window of width about 3.6e-5 (total mass 1) around 1/3; at the lower "
                     "end the slow multiplier pair reaches +1 and the family continues unstable, "
                     "at the upper end the family folds",
        "simo2002_total_mass_1": {
            "coordinate": "m3 = 1/3 + 2 dnu / sqrt(3) on the line m1 = m2",
            "dnu_minus": "-2.32e-5", "dnu_plus": "0.77e-5",
            "mass_range_in_stable_triangle": ["0.33330654", "0.33334673"],
            "evidence": "literature_numeric [FT preprint]"},
        "simo2002_converted_to_m1_eq_m2_eq_1": {
            "m3_min": 0.99987943, "m3_max": 1.00004001,
            "evidence": "conversion done here from Simo's rounded numbers"},
        "computed_here_m1_eq_m2_eq_1": {
            "m3_min": 0.999879110, "m3_max": 1.000040301,
            "dnu_minus": -2.3266e-5, "dnu_plus": 0.7756e-5,
            "evidence": "computed_here (validate.py section F); agrees with Simo's values to "
                        "the digits he quotes (differences 7e-8 and 6e-8 in dnu)"},
        "galan2002": "abstract only [ABS]: 'the solution is stable only in a narrow mass "
                     "interval'; the interval itself was not obtained from that paper",
    },
    "verdict_evidence": "theorem (linear stability: Kapela & Simo 2007 and Roberts 2007, both "
                        "computer-assisted/rigorous-numeric; KAM stability at fixed energy and "
                        "zero angular momentum: Kapela & Simo, arXiv:1105.3235)",
}


def _figure8_state(ic: Dict[str, str]):
    x1, y1 = float(ic["x1"]), float(ic["y1"])
    ax, ay = float(ic["v3x"]), float(ic["v3y"])
    q = [[x1, y1], [-x1, -y1], [0.0, 0.0]]
    v = [[-ax / 2, -ay / 2], [-ax / 2, -ay / 2], [ax, ay]]
    return q, v, float(ic["T"])


def figure_eight(refined: bool = False, rid: Optional[str] = None) -> Dict:
    """Chenciner-Montgomery figure-eight, masses 1, 1, 1, zero angular momentum.

    refined = False: Simo's 8-decimal starting values (closure limited to about 1e-8).
    refined = True:  the same symmetric form after a Newton correction with the period held at
                     Simo's T (17-digit strings stored in figure8_refined.json)."""
    ic = dict(FIGURE8_SIMO)
    if refined:
        ic = _figure8_refined_strings()
        if ic is None:
            raise RuntimeError("figure8_refined.json missing; run validate.py --write-refined")
    q, v, period = _figure8_state(ic)
    given = {
        "family": "figure_eight",
        "construction": "literature starting values (Simo, as printed in Chenciner & Montgomery "
                        "2000, Annals of Math. 152, 881-901), symmetric form; see ic_strings",
        "refined": bool(refined),
        "choreography": True,
        "angular_momentum": 0.0,
        "periodic_in_inertial_frame": True,
    }
    given.update(_FIGURE8_STABILITY)
    rid = rid or ("bench-figure8-refined" if refined else "bench-figure8-simo")
    return _record(rid, [1.0, 1.0, 1.0], q, v, period, 0.0, ic, given)


# --------------------------------------------------------------------------------------------
# (4) Hierarchical limit: circular binary + distant third body
# --------------------------------------------------------------------------------------------
def hierarchical(masses: Sequence[float] = (1.0, 1.0, 0.01), a_in: float = 1.0,
                 a_out: float = 5.0, retrograde: bool = False, refine: bool = True,
                 rid: Optional[str] = None) -> Dict:
    """Circular inner binary (bodies 1, 2) plus a distant third body on a circular orbit.

    Construction (Jacobi vectors r = q2 - q1, R = q3 - centre of mass of 1 and 2), t = 0 at a
    syzygy with all three bodies on the x axis and all velocities perpendicular to it:
        r = (a_in, 0),  r' = (0, u),   u0 = sqrt((m1 + m2) / a_in)
        R = (a_out, 0), R' = (0, w),   w0 = +-sqrt((m1 + m2 + m3) / a_out)   (- if retrograde)
    Two-body estimate: n_in = u0 / a_in, n_out = w0 / a_out; the configuration repeats up to a
    rotation after the synodic period T0 = 2 pi / (n_in - n_out), rotated by n_out T0.
    With refine = False these two-body values are returned (NOT an exact periodic orbit:
    closure error of order (m3 / m12) (a_in / a_out)^3 and (a_in / a_out)^2).
    With refine = True, (u, w, T/2) are corrected by Newton iteration (flow.refine_symmetric_
    syzygy; a_in and a_out held fixed) so that at T/2 the bodies are again collinear with
    perpendicular velocities; by the reversing symmetry the orbit is then exactly relative
    periodic: z(T) = R(relative_rotation) z(0). These are the "circular" hierarchical orbits
    (Poincare's periodic orbits of the first sort; for equal masses they should belong to the
    Broucke-Hadjidemetriou-Henon family - both attributions are recalled, not checked).
    """
    m = [float(x) for x in masses]
    m12, mt = m[0] + m[1], sum(m)
    u = math.sqrt(m12 / a_in)
    w = (-1.0 if retrograde else 1.0) * math.sqrt(mt / a_out)
    n_in, n_out = u / a_in, w / a_out
    period = 2.0 * math.pi / (n_in - n_out)
    theta = n_out * period
    two_body = {"u": u, "w": w, "period": period, "relative_rotation": theta}
    hist = None
    if refine:
        from flow import refine_symmetric_syzygy

        res = refine_symmetric_syzygy(m, a_in, a_out, u, w, 0.5 * period)
        u, w, period, theta, hist = res["u"], res["w"], res["period"], res["theta"], res["history"]
    from flow import jacobi_to_state

    z = jacobi_to_state(m, (a_in, 0.0), (0.0, u), (a_out, 0.0), (0.0, w))
    q, v = z[:6].reshape(3, 2), z[6:].reshape(3, 2)
    ratio = a_out / a_in
    q_out = m[2] / m12
    ma_crit = 2.8 * (1.0 + q_out) ** 0.4          # Mardling & Aarseth 2001, e_out = 0, coplanar
    given = {
        "family": "hierarchical_circular",
        "construction": "syzygy start with perpendicular velocities in Jacobi vectors; see "
                        "generators.hierarchical",
        "inner_pair": [0, 1],
        "a_in": float(a_in), "a_out": float(a_out), "retrograde": bool(retrograde),
        "refined": bool(refine),
        "two_body_estimates": two_body,
        "newton_residual_history": hist,
        "periodic_in_inertial_frame": False,
        "period_meaning": "relative period (synodic period of the inner pair with respect to "
                          "the outer body)",
        "semi_major_axis_ratio": ratio,
        "mardling_aarseth_critical_ratio_recalled": ma_crit,
        "linearly_stable_expected": True,
        "stability_class_expected": "EE",
        "verdict_evidence": (
            "expected stable: separation ratio %.3g is well above the empirical stability "
            "threshold for coplanar prograde hierarchical triples (about %.3g by the Mardling "
            "& Aarseth 2001 criterion, formula recalled from memory [MEM]); retrograde systems "
            "are stable to smaller ratios. No closed-form theorem is quoted; validate.py "
            "computes the Floquet multipliers of this orbit (computed_here)." % (ratio, ma_crit)),
    }
    ic = {"convention": "Jacobi syzygy start: r = q2-q1 = (a_in, 0), r' = (0, u), "
                        "R = q3-com12 = (a_out, 0), R' = (0, w); relative period T; "
                        "z(T) = R(theta) z(0)",
          "m1": _fmt(m[0]), "m2": _fmt(m[1]), "m3": _fmt(m[2]),
          "a_in": _fmt(a_in), "a_out": _fmt(a_out), "u": _fmt(u), "w": _fmt(w),
          "T": _fmt(period), "theta": _fmt(theta)}
    rid = rid or "bench-hier-%s-ratio%g-m%s" % ("retro" if retrograde else "pro", ratio, _mass_tag(m))
    return _record(rid, m, q, v, period, theta, ic, given)


# --------------------------------------------------------------------------------------------
# default set
# --------------------------------------------------------------------------------------------
#: mass triples used for the default Lagrange / Euler records (beta values in the comments)
_LAGRANGE_CASES = [
    # (masses, e)
    ((1.0, 0.01, 0.001), 0.0),     # beta ~ 0.29   stable (EE)
    ((1.0, 0.02, 0.01), 0.0),      # beta ~ 0.76   stable, just above the -1 resonance 3/4
    ((1.0, 0.03, 0.01), 0.0),      # beta ~ 1.006  unstable (CS), just above Routh's limit
    ((1.0, 1.0, 1.0), 0.0),        # beta = 9      unstable (HH boundary of CS at e = 0)
    ((3.0, 4.0, 5.0), 0.0),        # beta = 8.8125 unstable
    ((1.0, 0.01, 0.001), 0.3),     # elliptic, small beta: stable (EE)
    ((1.0, 0.02, 0.008), 0.1),     # elliptic, beta ~ 0.72: inside the EH tongue (unstable)
    ((1.0, 0.03, 0.012), 0.2),     # elliptic, beta ~ 1.06 > 1: EE (stabilised by eccentricity)
    ((1.0, 1.0, 1.0), 0.5),        # elliptic equal masses: hyperbolic
    ((1.0, 0.01, 0.001), 0.8),     # high eccentricity
]
_EULER_CASES = [
    ((1.0, 1.0, 1.0), 1, 0.0),
    ((3.0, 4.0, 5.0), 1, 0.0),
    ((3.0, 4.0, 5.0), 0, 0.0),
    ((1.0, 0.001, 0.01), 1, 0.0),
    ((1.0, 2.0, 3.0), 2, 0.3),
]
_HIER_CASES = [
    dict(masses=(1.0, 1.0, 0.01), a_in=1.0, a_out=5.0, retrograde=False),
    dict(masses=(1.0, 1.0, 0.01), a_in=1.0, a_out=5.0, retrograde=True),
    dict(masses=(1.0, 0.5, 0.1), a_in=1.0, a_out=8.0, retrograde=False),
    dict(masses=(1.0, 1.0, 1.0), a_in=1.0, a_out=10.0, retrograde=False),
]


def load(include_refined_figure8: bool = True, refine_hierarchical: bool = True) -> List[Dict]:
    """The default benchmark set. Deterministic; no network; a few seconds if the hierarchical
    orbits are refined (heyoka is imported only then)."""
    recs = [lagrange(m, e) for m, e in _LAGRANGE_CASES]
    recs += [euler(m, mid, e) for m, mid, e in _EULER_CASES]
    recs.append(figure_eight(refined=False))
    if include_refined_figure8 and os.path.exists(FIGURE8_REFINED_FILE):
        recs.append(figure_eight(refined=True))
    recs += [hierarchical(refine=refine_hierarchical, **kw) for kw in _HIER_CASES]
    ids = [r["id"] for r in recs]
    assert len(set(ids)) == len(ids), "duplicate ids"
    return recs


if __name__ == "__main__":
    import json

    for rec in load():
        g = rec["given"]
        print("%-44s T=%-20.15g rot=%-22.15g stable=%s class=%s" % (
            rec["id"], rec["period"], rec["relative_rotation"], g.get("linearly_stable_expected"),
            g.get("stability_class_expected")))
    if "--json" in sys.argv:
        print(json.dumps(load(), indent=1))
