"""The recommended size estimate of experiment 105 as one function of one orbit.
DEVELOPMENT PHASE: chosen on development data, not yet tested on fresh orbits.

    rho_self = sqrt( S2self * U / (2 pi kappa_exact) )

S2self is the twist reach S2 of REPORT.md section 3 with ONE rule changed: a pair (k, j) of a
resonance vector k and a mode j counts only if mode j takes part in the resonance (k_j != 0).
Nothing else differs from the stored S2 (order cap 4, sign rule, single-mode actions,
conversion with kappa_exact, c = 1).  No number in this file was fitted to a measured radius.

Self-contained (numpy only), so that a pipeline can import it without the rest of the experiment.
"""
from __future__ import annotations

import math

import numpy as np

ORDER_CAP = 4          # from the definition of S2 (REPORT.md section 3); not tuned here

#: resonance vectors k with 0 < |k1| + |k2| <= cap, one of each pair +-k (first non-zero
#: component positive), in the order of rfi.normal_form.resonances / m_lib.KLIST
def resonance_vectors(cap=ORDER_CAP):
    return [(k1, k2) for k1 in range(0, cap + 1) for k2 in range(-cap, cap + 1)
            if 0 < abs(k1) + abs(k2) <= cap and not (k1 == 0 and k2 < 0)]


def twist_reach_self(omega, sigma, tau, U, kappa_exact, order_cap=ORDER_CAP, self_rule=True):
    """Size estimate of the regular region of one linearly stable repeating orbit.

    Inputs (all from the orbit alone, as stored by rfi.normal_form.analyse and by
    experiments/101_predictor_dev/p01_orbit_quantities.py):
      omega        (omega_1, omega_2), stability angles in turns per period, omega_1 <= omega_2
      sigma        (sigma_1, sigma_2), Krein signs, each +1 or -1
      tau          2 x 2 twist matrix (raw units, symmetric): omega_i(I) = omega_i + sum_j tau_ij I_j
                   with the signed action I_j = 2 pi sigma_j |z_j|^2
      U            period times the modulus of the energy (the stored `action_unit`)
      kappa_exact  phase average of (|c_1|^2 + |c_2|^2) / 4 (experiment 101, section 3.1)

    Definition.  For every resonance vector k = (k1, k2) with 0 < |k1| + |k2| <= order_cap (one of
    each pair +k, -k) and every mode j in {1, 2} with k_j != 0:
        x   = k1 omega_1 + k2 omega_2,   k0 = numpy.round(x)  (an exact half goes to the even
              whole number, as in the stored code),   d_k = k0 - x
        a   = (tau^T k)_j = sum_l tau_lj k_l
        the pair is admissible when a != 0 and (d_k / a) * sigma_j >= 0
        A_kj = |d_k / a| / U                     (scale-free single-mode action)
    S2self = min of A_kj over admissible pairs.   radius = sqrt(S2self * U / (2 pi kappa_exact)).

    Tie rule (it only decides which pair is reported; the radius is the same): among pairs whose
    A agrees to a relative 1e-9, the lowest order |k1| + |k2|, then the earlier k in
    `resonance_vectors`, then mode 1.

    Undefined cases.  status "ok": a radius is returned.  status "no_admissible_pair": no pair
    is admissible; radius is NaN and a pipeline must abstain for the orbit (count it).  status
    "bad_input": a non-finite input, a sigma that is not +-1, U <= 0 or kappa_exact <= 0; radius
    is NaN.  A radius of 0 (d_k = 0 exactly) is returned as 0 with status "ok".

    With self_rule=False the function returns the stored S2 and rho_S2 (the reference).

    Yes/no reading: "regular at distance rho" when the orbit is linearly stable and rho <= radius.
    """
    out = {"radius": float("nan"), "action_hat": float("nan"), "k": None, "k0": None, "mode": None,
           "order": None, "d": float("nan"), "n_admissible": 0, "status": "bad_input"}
    try:
        om = np.asarray(omega, dtype=float).reshape(2)
        sg = np.asarray(sigma, dtype=float).reshape(2)
        ta = np.asarray(tau, dtype=float).reshape(2, 2)
        U = float(U)
        kap = float(kappa_exact)
    except (TypeError, ValueError):
        return out
    if not (np.all(np.isfinite(om)) and np.all(np.isfinite(ta)) and np.all(np.abs(sg) == 1.0)
            and math.isfinite(U) and U > 0 and math.isfinite(kap) and kap > 0):
        return out
    pairs = []
    for i, k in enumerate(resonance_vectors(order_cap)):
        x = k[0] * om[0] + k[1] * om[1]
        k0 = float(np.round(x))
        d = k0 - x
        a = ta.T @ np.array(k, dtype=float)
        for j in (0, 1):
            if self_rule and k[j] == 0:
                continue
            if a[j] == 0.0:
                continue
            act = d / a[j]
            if not act * sg[j] >= 0:
                continue
            pairs.append((abs(act) / U, abs(k[0]) + abs(k[1]), i, j + 1, k, int(k0), d))
    n_adm = len(pairs)
    best = None
    if pairs:
        a_min = min(p[0] for p in pairs)                       # the radius uses the exact minimum
        tied = [p for p in pairs if p[0] <= a_min * (1 + 1e-9)]
        t = min(tied, key=lambda p: (p[1], p[2], p[3]))        # reported pair: order, list position, mode
        best = (a_min, t[1], t[4], t[5], t[3], t[6])
    out["n_admissible"] = n_adm
    if best is None:
        out["status"] = "no_admissible_pair"
        return out
    A, order, k, k0, mode, d = best
    out.update(radius=math.sqrt(A * U / (2.0 * math.pi * kap)), action_hat=A, k=k, k0=k0, mode=mode,
               order=order, d=d, status="ok")
    return out


def predict_regular(rho, radius, linearly_stable=True):
    """The yes/no rule: 1 when the orbit is linearly stable and rho <= radius, else 0;
    None (abstain) when the radius is undefined."""
    if not linearly_stable:
        return 0
    if radius is None or not math.isfinite(radius):
        return None
    return int(rho <= radius)


def twist_cap_radius(tau, kappa_exact, c):
    """Secondary quantity (candidate E2 of the README; NOT part of the recommended estimate):
    c * rho_tw with rho_tw = 1 / sqrt(2 pi kappa_exact max_ij |tau_ij|), the distance at which
    the largest entry of the twist matrix, applied to the mean first-order action of a
    displacement, shifts a stability angle by one turn.  (With the scale-free tau_hat = tau U
    this is sqrt(U / (2 pi kappa_exact max |tau_hat_ij|)); U cancels.)  c is a number tuned on
    development data and must be passed explicitly.  NaN for a non-finite input, kappa <= 0 or
    a twist matrix that is identically zero."""
    try:
        ta = np.asarray(tau, dtype=float).reshape(2, 2)
        kap = float(kappa_exact)
        c = float(c)
    except (TypeError, ValueError):
        return float("nan")
    tmax = float(np.max(np.abs(ta))) if np.all(np.isfinite(ta)) else float("nan")
    if not (math.isfinite(tmax) and tmax > 0 and math.isfinite(kap) and kap > 0 and math.isfinite(c)):
        return float("nan")
    return c / math.sqrt(2.0 * math.pi * kap * tmax)


C_TW_DEVELOPMENT = 0.2571168418001558   # median of rho_50 / rho_tw over the 44 orbits of the opened family with
                                        # equal Krein signs and a radius inside the ladder (results/105_refine_empirical/final.json)


def radius_with_twist_cap(omega, sigma, tau, U, kappa_exact, c=C_TW_DEVELOPMENT):
    """Candidate E2: min(rho_self, c * rho_tw).  Undefined (NaN) only when both terms are; when
    one term is undefined the other is returned."""
    r1 = twist_reach_self(omega, sigma, tau, U, kappa_exact)["radius"]
    r2 = twist_cap_radius(tau, kappa_exact, c)
    return float(np.fmin(r1, r2))
