"""Round 4 design, scout "families": starting guesses from two Kepler ellipses, and the family
follower used by the generators g1 (planetary resonant), g2 (co-orbital 1:1) and g3 (eccentric
hierarchical). DEVELOPMENT PHASE, BLIND (see f_lib.py). Only the orbit is built here.

Parametrisation. Body 3 and body 2 are "the inner pair" (r2 - r3 = (1, 0) at t = 0), body 1 is
"the outer body". The signed eccentricity eps of a Kepler ellipse started at an apse: eps > 0
means the start is the pericentre (distance a (1 - eps)), eps < 0 the apocentre (distance
a (1 + |eps|) = a (1 - eps)). The inner relative speed at t = 0 is w_in = sqrt(m23 (1 + eps_in))
(the pair's separation is 1), so eps_in = w_in^2 / m23 - 1 is a quantity of the starting state:
it is the family parameter that the solver pins. `side` = +1: body 1 starts on the side of body
2 (x1 > 1); -1: on the side of body 3 (x1 < 0). `sense` = +1 prograde, -1 retrograde.
"""
from __future__ import annotations

import math

import numpy as np

import f_lib as F


def kepler_guess(masses, p, q, eps_in, eps_out, side=+1, sense=+1):
    """(x1, v1, v2, T, theta) of two Kepler ellipses with period ratio p : q (the inner pair makes
    p revolutions while the outer body makes q), both started at an apse on the x axis."""
    m1, m2, m3 = masses
    m23, M = m2 + m3, m1 + m2 + m3
    a_in = 1.0 / (1.0 - eps_in)
    w_in = math.sqrt(m23 * (1.0 + eps_in))
    n_in = math.sqrt(m23 / a_in ** 3)
    n_out = n_in * q / p
    a_out = (M / n_out ** 2) ** (1.0 / 3.0)
    r_out = a_out * (1.0 - eps_out)
    W = sense * side * math.sqrt(M * (1.0 + eps_out) / r_out)
    x1 = m2 / m23 + side * r_out
    v1 = W * m23 / M
    v2 = -m1 * v1 / m23 + m3 / m23 * w_in
    T = 2.0 * math.pi * p / n_in
    return np.array([x1, v1, v2, T, 0.0]), {"a_in": a_in, "a_out": a_out, "w_in": w_in, "n_in": n_in}


def eps_in_of(y, masses):
    m1, m2, m3 = masses
    w = y[2] + (m1 * y[1] + m2 * y[2]) / m3
    return w * w / (m2 + m3) - 1.0


def eps_out_of(y, masses):
    """Signed osculating eccentricity of body 1 about the pair's centre of mass at t = 0."""
    m1, m2, m3 = masses
    m23, M = m2 + m3, m1 + m2 + m3
    r = abs(y[0] - m2 / m23)
    W = y[1] * M / m23
    return r * W * W / M - 1.0


def solve_at(masses, p, q, eps_in, eps_out, side, sense, y_start=None, max_iter=40):
    """One member: eps_in pinned (through the inner relative speed), theta free."""
    y0, g = kepler_guess(masses, p, q, eps_in, eps_out, side, sense)
    if y_start is not None:
        y0 = np.asarray(y_start, dtype=float).copy()
    w_in = math.sqrt((masses[1] + masses[2]) * (1.0 + eps_in))
    r = F.solve_sym(y0, masses, [F.pin_inner_speed(masses, w_in)], max_iter=max_iter)
    return r


def winding_ok(desc, p, q, sense, tol=0.02):
    """Is it the intended orbit: over one relative period the pair (2, 3) turns p times and body 1
    turns q times (times `sense`), both up to the common rotation theta?"""
    w = desc["winding"]["pair23"]
    th = desc["theta_turns"]
    a = w["inner_turns"] - th
    b = w["outer_turns"] - th
    k = round(a - p)                      # theta is known modulo one turn
    return bool(abs(a - p - k) < tol and abs(b - sense * q - k) < tol)
