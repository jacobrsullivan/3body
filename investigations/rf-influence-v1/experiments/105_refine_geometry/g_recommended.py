"""The recommended candidate of experiment 105 as one function. DEVELOPMENT phase, exploratory.

rho_geo: predicted radius of the regular region of ONE linearly stable planar repeating orbit,
from the orbit alone (candidate `frac_prim` of g_cands.py).

Inputs
  omega (2), sigma (2), tau (2 x 2)   stability angles (turns per period), Krein signs and twist
                                      matrix of rfi.normal_form.analyse (twist status "ok")
  U                                   T |H|, the stored action unit
  c (G, 2, 4) complex, w (G,)         mode projections c_j(phi) on the 2,048 phases of
                                      g01_cmodes.mode_projections and the phase weights
  mult, m                             number of circuits K of the primitive orbit in the record
                                      and the whole numbers m_j with omega_j = K omega'_j - m_j
                                      (g06_primitive.work); (1, (0, 0)) for a single-circuit record
Numbers
  F12 = 0.25, F3 = 0.5                tuned on the opened family only (g02_tune.py, tuned.json)
  order cap 4, quantile 1/2, f4 = 1, 2 pi   fixed by the construction
  128 directions (seed [20261228, 1]), every second phase   numerical design

Formula
  1. Lines. For each k = (k1, k2), 0 < |k1| + |k2| <= 4, one of each pair +-k: x = k . omega;
     admitted whole numbers n are those with n + k . m a multiple of K; take the largest admitted
     n <= x and the next one (n + K); d = n - x; a line with d = 0 is skipped. Lines with the same
     (k1, k2, n) / gcd(|k1|, |k2|, |n|) are one line; its order is the lowest |k1| + |k2| among them.
     g = tau_hat^T k / d with tau_hat = tau U.
  2. Rays. For each phase phi (weight w) and each direction xi of the fixed design:
     a_j = 2 pi sigma_j |xi . c_j(phi)|^2 / U  (j = 1, 2).
  3. Level of a ray: Lambda = max over lines of (g . a) / f_order, f_1 = f_2 = F12, f_3 = F3, f_4 = 1.
  4. The ray is lost at rho_ray = Lambda^(-1/2) if Lambda > 0, never (+inf) otherwise.
  5. rho_geo = the smallest rho at which the cumulated weight of the rays with rho_ray <= rho
     reaches 1/2.
Yes/no reading: "regular at distance rho" when the orbit is linearly stable and rho <= rho_geo.

Ties and undefined terms
  * several lines giving the same level: irrelevant (a maximum);
  * (tau_hat^T k) . a <= 0: the ray never meets that line;
  * d = 0 (the orbit sits on a line of order <= 4): the line is skipped; the normal form is not
    defined there, so the caller should treat the orbit as an abstention (did not occur);
  * fewer than half of the rays are ever lost: returns +inf ("no finite radius"; the yes/no rule
    then says yes at every distance; report the count; did not occur on 401 development orbits);
  * verdict not "linearly stable", or twist status not "ok": do not call; abstain.
"""
from __future__ import annotations

import numpy as np

import g_geom as GG

F12 = 0.25
F3 = 0.5
PHASE_STEP = 2


def rho_geo(omega, sigma, tau, U, c, w, mult=1, m=(0, 0), f12=F12, f3=F3):
    tau_hat = np.asarray(tau, dtype=float) * float(U)
    lines = GG.resonance_lines(tuple(omega), tuple(sigma), tau_hat, 4, "both", mult, m)
    a, wt = GG.cloud(c, w, sigma, float(U), GG.directions(), PHASE_STEP)
    frac = {1: f12, 2: f12, 3: f3, 4: 1.0}
    return GG.radius_rules(a, wt, lines, [(GG.select(lines), 1, frac)], 0.5)


def rho_geo_from_prep(orb, twist):
    """End to end from the stored records of prep.jsonl (fields `orb` and `twist`): integrates one
    period of the first-order variational equations twice (mode projections; primitive period)."""
    import g01_cmodes
    import g06_primitive
    mp = g01_cmodes.mode_projections(orb, twist["omega"])
    pr = g06_primitive.work({"set": "", "orb": orb, "twist": twist})
    return rho_geo(twist["omega"], [int(s) for s in twist["sigma"]], np.asarray(twist["tau"], dtype=float),
                   float(twist["action_unit"]), mp["c"], mp["w"], pr["prim_mult"], (pr["m_1"], pr["m_2"]))
