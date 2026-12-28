"""Step 5. Two textbook one-degree-of-freedom islands, computed numerically, to check a statement
of the note that is otherwise from memory: how far, in action, the separatrix of an island lies
from the centre, as a fraction of the action at which the LINEAR change of the frequency with
the action (the twist at the centre) would bring the frequency to zero.

  pendulum      H = p^2 / 2 - cos x            (the model of a libration island)
  cubic well    H = p^2 / 2 + x^2 / 2 - x^3/3  (the model of an island that ends at a saddle)

For each: the action J(E) = (1 / 2 pi) x area enclosed by the level curve, by quadrature; the
frequency omega = dE / dJ by differences; the twist d omega / d J at the centre from the two
smallest actions; J_lin = -omega(0) / twist; J_sep = the action of the separatrix. The fraction
J_sep / J_lin is the "fraction of the way to the line omega = 0" at which such an island ends.
Rule text of campaign 1, step R4-8: fraction 0.25 for lines of order 1 and 2 (tuned).
"""
from __future__ import annotations

import json
import math

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

import theory_lib as T


def action(V, E, lo, hi):
    f = lambda x: math.sqrt(max(2 * (E - V(x)), 0.0))
    val, _ = quad(f, lo, hi, limit=400)
    return 2 * val / (2 * math.pi)


def island(V, x_c, x_s, right_wall):
    """x_c the centre, x_s the saddle; right_wall(E) and the turning points by root finding."""
    E_c, E_s = V(x_c), V(x_s)
    out = []
    for frac in (1e-4, 2e-4, 4e-4):
        E = E_c + frac * (E_s - E_c)
        a, b = right_wall(E)
        out.append((action(V, E, a, b), E))
    (J1, E1), (J2, E2), (J3, E3) = out
    w12 = (E2 - E1) / (J2 - J1)
    w23 = (E3 - E2) / (J3 - J2)
    twist = (w23 - w12) / ((J3 - J1) / 2)
    w0 = w12 - twist * ((J1 + J2) / 2)
    a, b = right_wall(E_s)
    J_sep = action(V, E_s, a, b)
    J_lin = -w0 / twist
    return {"omega_centre": w0, "twist_centre": twist, "J_lin": J_lin, "J_sep": J_sep,
            "fraction_in_action": J_sep / J_lin, "fraction_in_amplitude": math.sqrt(J_sep / J_lin)}


def main():
    Vp = lambda x: -math.cos(x)
    pend = island(Vp, 0.0, math.pi, lambda E: (-math.acos(-E), math.acos(-E)))
    Vc = lambda x: x * x / 2 - x ** 3 / 3

    def walls(E):
        left = brentq(lambda x: Vc(x) - E, -0.5 - 1e-9, 0.0)
        right = brentq(lambda x: Vc(x) - E, 0.0, 1.0)
        return left, right
    cub = island(Vc, 0.0, 1.0, walls)
    res = {"pendulum": pend, "cubic_well": cub,
           "closed_forms_from_memory": {"pendulum": 1 / math.pi, "cubic_well": 1 / (2 * math.pi)},
           "fraction_of_campaign_1_for_orders_1_and_2": 0.25}
    json.dump(res, open(T.OUT / "model_islands.json", "w"), indent=1)
    for k in ("pendulum", "cubic_well"):
        print(k, {a: round(b, 5) for a, b in res[k].items()}, "closed form", round(res["closed_forms_from_memory"][k], 5))


if __name__ == "__main__":
    main()
