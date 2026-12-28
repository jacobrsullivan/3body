#!/usr/bin/env python
"""Independent check of the WP2 claims (reduction and collision regularisation).

What is being tested
--------------------
WP2 claims that the Newtonian three-body problem can be rewritten, without
changing the physics, (i) in reduced Jacobi coordinates, (ii) on a 9-coordinate
rotation-reduced chart, and (iii) on an atlas of three charts built from two
Kustaanheimo-Stiefel (KS) spinors each, all sharing the clock
dt/ds = r12*r23*r31, in which isolated two-body collisions are ordinary points.

How it is tested
----------------
Checks A-C use only code in this file, derived from the mathematics, plus the
external REBOUND/IAS15 integrator.  The KS map here is the classical 1965
convention, which is NOT the convention the project uses, so agreement cannot
come from a shared formula.  Checks D import the project code as the object
under test and compare it with the A-C code and with plain Newton.  To read the
project's coordinates, D transcribes the project's documented KS position map
(x_doc) and circle action (xi_doc, rot_doc), and nothing else.

Derivation used here.  For bodies (a,b,c), total momentum zero:
  X1=ra-rc, X2=rb-rc, W1=pa, W2=pb  (canonical pairs)
  H = W1^2/2mu1 + W2^2/2mu2 + W1.W2/mc - k1/|X1| - k2/|X2| - k3/|X1-X2|
  mu1=ma*mc/(ma+mc), k1=G*ma*mc (mu2,k2: same with b for a), k3=G*ma*mb
KS: X=X(u) quadratic, |X|=|u|^2=r, W = J(u)P/(4r), J=dX/du, and
  |P|^2 = 4r|W|^2 + Xi^2/r,  Xi = f(u).P,  f = generator of the gauge circle.
Multiplying (H+pt) by r1*r2*r3 at Xi=0 cancels every 1/r1 and 1/r2:
  K = r3*[ r2(|P1|^2/8mu1-k1) + r1(|P2|^2/8mu2-k2)
           + (J1P1).(J2P2)/(16mc) + pt*r1*r2 ] - k3*r1*r2.

What the collision checks establish
-----------------------------------
D9 compares the project's regularised flow with the regularised flow coded
here; both integrate the same K, so their very small difference is agreement
between two codes, not the accuracy of the collision outcome.  The link to
unregularised Newtonian motion is B6/B7 (own flow) and D9b (project flow):
agreement with the limit of near-miss Newtonian orbits, at the 1e-7 to 1e-6
level reached by the smallest kick.

How it runs
-----------
Independent parts run in worker processes.  Every integration has an evaluation
budget, chart switches are capped, and every part has a wall-clock limit.  The
JSON file is always written.  Each check named in PARTS appears in it exactly
once: a check that raised, was not reached, timed out or produced a NaN or
infinite number is recorded as failed, with the reason.

The original criteria were written before the first run.  Everything added or
altered later is post-hoc and is listed, with the earlier outcome, in
CRITERIA_CHANGES.  Two groups of checks carry "post_hoc": true in the JSON, and
"post_hoc_kind" tells them apart: "added" (the check did not exist in the first
run) and "altered" (its criterion, reference or stopping rule was changed after
its result had been seen).  Not flagged: the stricter rules applied to every
check alike (NaN, budgets, time limits) and changes of wording only.
"""

from __future__ import annotations

import argparse
import functools
import json
import math
import multiprocessing as mp
import os
import re
import signal
import sys
import time
import traceback
from multiprocessing.connection import wait
from pathlib import Path
from types import SimpleNamespace

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")

IMPORT_ERROR = None
try:  # a missing package must still produce a JSON verdict
    import jax

    jax.config.update("jax_enable_x64", True)
    import jax.numpy as jnp
    import numpy as np
    import rebound
    import scipy
    import sympy as sp
    from scipy.integrate import solve_ivp
except Exception as _exc:  # noqa: BLE001
    IMPORT_ERROR = repr(_exc)

CRITERIA_CHANGES: list[str] = [
    "B6/B7 (after the first run): numerical thresholds unchanged, reference replaced. The first run used IAS15 for every "
    "kick and FAILED (B6 p in [-0.24,0.44], last error 3.7e-2; B7 p in [-0.26,0.31], last error 2.7e-2). Diagnosis: in "
    "barycentric double precision IAS15 loses the energy of these grazing orbits (dE/E about 1e-5, 1e-3, 6e-2 at kicks "
    "3e-3, 1e-3, 3e-4), so it is not a valid reference there. The near misses are now integrated with plain Newton in "
    "coordinates relative to one colliding body. IAS15 is still used where it is accurate (kick 1e-2, check B8).",
    "B6 (after the first run): the requirement that the new reference conserves energy to 1e-5 is post-hoc. The observed "
    "3.8e-6 was within a factor of 3 of it. The later revision also applies it to the orbits kicked the other way, which "
    "brings the observed value to 6.8e-6: this is a sanity limit, not a comfortable margin.",
    "B7 (disclosure only, criterion unchanged): the exponent has always been fitted to the three largest kicks "
    "(1e-2, 3e-3, 1e-3), while B6 uses all four; earlier output wrongly said 'as in B6'. The four-kick exponent is now "
    "printed as well; its lowest value, 1.38, would NOT meet the 1.7 threshold. At 3e-4 the averaged error (up to 5e-7) no "
    "longer falls quadratically; the reference energy error there is up to 7e-6, a likely but not proven cause.",
    "C2 (after the first run): the first run FAILED only because it demanded >=2 chart switches (its error was 1.4e-12). In "
    "the Pythagorean problem the edge left unregularised is never the shortest, so no switch is needed. The switch demand "
    "was moved to the new checks C2b and D10b; the C2 error threshold is unchanged.",
    "C2b/D10b are post-hoc: added after the first run (12 random systems to t=10, error<=1e-6, >=5 switches in total). The "
    "1e-6 threshold and the ensemble design were fixed after an exploratory run on different seeds with a shorter horizon.",
    "D2 (after the first run): the first run FAILED (ellipses 9.4e-2) because of a bug in this file's own Kepler solver "
    "(eccentricity vector divided by e at e=0). Solver rewritten with Lagrange f,g functions; thresholds unchanged.",
    "Overall count: the first run passed 41 of 45. After the changes above the script passed 47 of 47.",
    "Revision after an external review of the 47-check version. Added post-hoc, with thresholds written before each check "
    "was first run: D8b, D8bn, D9b, D12, D12n, D13, D14, D15, D15n, D16. They cover project functions, and one comparison "
    "with Newton, that the earlier version did not test. All ten passed on their first run, but that run as a whole passed only "
    "51 of 57, see the entry on the B1n controls.",
    "Same revision, stricter pass rules for all checks: NaN or infinity in any number a check depends on is a failure "
    "(before, Python's max() could silently drop a NaN); integrations have evaluation budgets and must reach their target; "
    "chart switches are capped and must return a different chart that regularises the shortest edge; parts have a wall-clock "
    "limit. No numerical threshold of the 47 earlier checks was changed. In B5 an integration that fails or exhausts its "
    "budget still counts as 'does not get through', as before.",
    "Same revision, B1n controls: the method text said every wrong variant was compared at t>=1. One of the 30 runs (missing "
    "cross term, first system) in fact collapses and stalls at t=0.94. The controls now stop at 20 times the correct "
    "fictitious time and report how many stalled; the error threshold and the smallest errors are unchanged. A stricter rule was "
    "tried first: the first run of this revision required every control run to reach t=1. The stalled run stopped it with the error "
    "'integration ended without reaching its target', so B1 and the five B1n checks, which share one function, were recorded as "
    "failed (51/57). The rule was then relaxed to the present one, and 57/57 passed.",
    "Same revision, wording only: B1n_nonzero_xi now says that the state also leaves the K=0 shell; D9 no longer calls "
    "agreement with this file's own regularised flow the 'correct' outcome; B2 claims bounded speed rather than smoothness.",
    "Second revision, after a second external review of the 57-check version (57/57 passed). That review put four wrong results into "
    "copies of the project code and no check failed: r12 and r23 exchanged in ordered_pair_distances, MultiKSFlow.hamiltonian "
    "reported as 2K+1, transition_chart recomputing p_t, and a wrong sign in SO3LeafState.to_euclidean_quotient. Added post-hoc, with "
    "thresholds written before each check was first run: D17, D17n, D18, D18n, D19, D19n, D20. All seven passed on their first run (64/64 in total).",
    "Same revision, disclosure only: 'post_hoc' had been set only for the 12 added checks. It is now also set, as 'altered', for the "
    "checks changed after a result was seen: B6, B6n and B7 (new reference), C2 (switch demand removed), D2 (own Kepler solver "
    "rewritten) and the five B1n controls (stopping rule). No criterion was changed by this.",
]
ADDED = {
    "C2b_chart_switching",
    "D10b_project_chart_switching",
    "D8b_project_transitions_canonical",
    "D8bn_scaled_momentum",
    "D9b_project_vs_near_misses",
    "D12_project_collision_shell",
    "D12n_wrong_shell_momentum",
    "D13_project_xi_rates",
    "D14_project_positions",
    "D15_project_gauge_angles",
    "D15n_ignored_angles",
    "D16_project_switch_policy",
    "D17_project_reported_values",
    "D17n_exchanged_distances",
    "D18_project_off_shell_transitions",
    "D18n_recomputed_energy",
    "D19_project_so3_inverse",
    "D19n_wrong_sign",
    "D20_project_body_frame_flow",
}
ALTERED = {
    "B1n_wrong_reduced_mass",
    "B1n_missing_cross_term",
    "B1n_wrong_sundman_factor",
    "B1n_nonzero_xi",
    "B1n_off_energy_shell",
    "B6_limit_of_near_misses",
    "B6n_pass_through",
    "B7_limit_symmetric",
    "C2_pythagorean",
    "D2_project_kepler",
}


def post_hoc(cid):
    """The two post-hoc fields of a check record."""
    kind = "added" if cid in ADDED else "altered" if cid in ALTERED else None
    return dict(post_hoc=kind is not None, post_hoc_kind=kind)


LIMITATIONS: list[str] = [
    "Numerical checks cover finite samples (masses 0.4-2.5 and the 3-4-5 problem, G 0.6-1.5, times mostly up to 10). They "
    "support the claims; they do not prove them for all parameters. Only the Jacobi and KS identities (A1-A7) are proved "
    "symbolically. The regularised-Hamiltonian identity A8 is checked exactly at 8 random rational points.",
    "Collision passage uses one mass set and one collision geometry per channel, each in both regularising charts.",
    "The project agrees with an independently coded regularised flow through collision (D9). Both integrate the same K. "
    "Agreement with unregularised Newtonian motion is the near-miss limit, B7 and D9b, and is several orders of magnitude "
    "coarser. Below a kick of 1e-2 that reference is this file's own Newton integrator, checked only by its own energy.",
    "Smoothness at the collision is supported by a pole-free K (A8), bounded field speed (B2) and convergence of near misses. "
    "No separate analyticity proof is given.",
    "B5 shows that one standard unregularised integrator fails with a fixed budget. It says nothing about every integrator.",
    "D13: the true rate of Xi is zero, so a function that always returned zero could not be told apart from a correct one.",
    "The published Pythagorean outcome used in C3 is cited from memory; the paper was not consulted.",
    "Public functions of the tested project modules that no check calls: ks: ZeroMomentumQuotient and, in NegativeEnergyKSSystem, "
    "gravitational_parameter, kepler_hamiltonian, regularized_hamiltonian, validate_shell, vector_field. pairwise_ks: "
    "pairwise_dimension_accounting, kepler_parameters, act_s1_cubed. so3_reduction_v1: poisson_rank, symplectic_leaf_dimension, casimir "
    "and the other short accessors and wrapper methods of SO3LeafState. threebody_reduction: jacobi_coordinate_matrix, JacobiPhaseState.to_inertial, the "
    "dimension accessors, and the energy, angular-momentum and pair-vector methods of the quotient states. The body-frame derivative and "
    "angular velocity returned by euclidean_reduced_flow are not compared with anything.",
    "Not tested: the one-channel campaigns (upstairs_ks), exploratory and legacy WP2 code. Outside the project's claims and "
    "not tested beyond refusal of such inputs (D11): triple collision, nonzero-Xi reduction, collinear SO(3) charts.",
]
CHARTS = {"central-1": (1, 2, 0), "central-2": (2, 0, 1), "central-3": (0, 1, 2)}
RTOL, ATOL = 1e-13, 1e-15
MAX_SWITCHES = 200
BUDGET_OWN = 1_000_000  # evaluations per integration; the slowest legitimate one needs about 23000
BUDGET_PROJECT = 100_000  # evaluations per project trajectory; the slowest legitimate one needs about 12000

CHECKS: dict[str, dict] = {}  # filled in the worker that runs the part
OBSERVATIONS: dict[str, object] = {}


class FlowError(RuntimeError):
    """An integration failed, ran out of budget or did not reach its target."""


def clean(text):
    """Remove machine-specific directories from a message, keeping the file name."""
    return re.sub(r"(?<![\w.<])/(?:[^\s/'\":,()]+/)+", "<path>/", str(text))


def hi(*values):
    """max() that never drops a NaN."""
    values = [
        float(v)
        for v in (values[0] if len(values) == 1 and np.ndim(values[0]) else values)
    ]
    return math.nan if any(math.isnan(v) for v in values) else max(values)


def lo(*values):
    """min() that never drops a NaN."""
    values = [
        float(v)
        for v in (values[0] if len(values) == 1 and np.ndim(values[0]) else values)
    ]
    return math.nan if any(math.isnan(v) for v in values) else min(values)


def record(cid, claim, method, observed, criterion, passed, kind="reference", nums=()):
    """nums: every number the verdict depends on; a NaN or infinity among them fails the check."""
    if cid in CHECKS:
        raise RuntimeError(f"check {cid} recorded twice")
    nums = [float(v) for v in nums]
    observed = clean(observed)
    if not all(math.isfinite(v) for v in nums):
        passed, observed = False, observed + "  [rejected: NaN or infinite value]"
    CHECKS[cid] = dict(
        id=cid,
        claim_tested=claim,
        method=method,
        observed=observed,
        criterion=criterion,
        passed=bool(passed),
        kind=kind,
        **post_hoc(cid),
        values=[v if math.isfinite(v) else str(v) for v in nums],
    )


def scaled(a, b):
    """Largest difference, relative to max(1,|b|); NaN if either argument is not finite."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if a.shape != b.shape or not (np.all(np.isfinite(a)) and np.all(np.isfinite(b))):
        return math.nan
    return float(np.max(np.abs(a - b)) / max(1.0, np.max(np.abs(b))))


def integrate(rhs, span, y0, budget=BUDGET_OWN, must_stop=False, **options):
    """DOP853 with an evaluation budget, refusal of NaN and a mandatory success flag."""
    used = 0

    def counted(t, w):
        nonlocal used
        used += 1
        if used > budget:
            raise FlowError(
                f"evaluation budget of {budget} exhausted at independent variable {t:.6g}"
            )
        out = np.asarray(rhs(t, w), float)
        if not math.isfinite(out.sum()):
            raise FlowError(
                f"right-hand side is not finite at independent variable {t:.6g}"
            )
        return out

    sol = solve_ivp(counted, span, y0, method="DOP853", **options)
    if not sol.success:
        raise FlowError(sol.message)
    if must_stop and sol.status != 1:
        raise FlowError("integration ended without reaching its target")
    if not np.all(np.isfinite(sol.y[:, -1])):
        raise FlowError("final state is not finite")
    return sol


# ---------------------------------------------------------------------------
# Own KS map (classical 1965 convention), generic over numpy/jax/sympy scalars
# ---------------------------------------------------------------------------
def L3(u):
    """First three rows of the classical KS matrix; dX/du = 2*L3."""
    a, b, c, d = u
    return [[a, -b, -c, d], [b, a, -d, -c], [c, d, a, b]]


def X_own(u):
    a, b, c, d = u
    return [a * a - b * b - c * c + d * d, 2 * (a * b - c * d), 2 * (a * c + b * d)]


def fiber(u):
    """Fourth row: direction in which X(u) does not change."""
    a, b, c, d = u
    return [d, -c, b, -a]


def lift(x, w, angle=0.0):
    """Spinor (u,P) over the physical pair (x,w) with Xi=0, rotated by a gauge angle."""
    r = np.linalg.norm(x)
    if x[0] >= 0:
        a = np.sqrt((r + x[0]) / 2)
        u = np.array([a, x[1] / (2 * a), x[2] / (2 * a), 0.0])
    else:
        b = np.sqrt((r - x[0]) / 2)
        u = np.array([x[1] / (2 * b), b, 0.0, x[2] / (2 * b)])
    c, s = np.cos(angle), np.sin(angle)
    u = c * u + s * np.array(fiber(u))
    return u, 2 * np.array(L3(u)).T @ w


# ---------------------------------------------------------------------------
# Newton in inertial coordinates (own), REBOUND wrapper, conserved quantities
# ---------------------------------------------------------------------------
def newton_rhs(y, m, G):
    x, v = y[:9].reshape(3, 3), y[9:]
    a = np.zeros((3, 3))
    for i in range(3):
        for j in range(3):
            if i != j:
                d = x[j] - x[i]
                a[i] += G * m[j] * d / np.linalg.norm(d) ** 3
    return np.concatenate((v, a.ravel()))


def energy(y, m, G):
    x, v = y[:9].reshape(3, 3), y[9:].reshape(3, 3)
    pot = sum(
        m[i] * m[j] / np.linalg.norm(x[i] - x[j]) for i, j in ((0, 1), (1, 2), (0, 2))
    )
    return 0.5 * np.sum(m[:, None] * v * v) - G * pot


def ang_mom(y, m):
    x, v = y[:9].reshape(3, 3), y[9:].reshape(3, 3)
    return np.sum(m[:, None] * np.cross(x, v), axis=0)


def to_com(x, v, m):
    x = x - (m @ x) / m.sum()
    v = v - (m @ v) / m.sum()
    return np.concatenate((x.ravel(), v.ravel()))


def ias15(y, m, G, dt):
    sim = rebound.Simulation()
    sim.G = G
    sim.integrator = "ias15"
    for i in range(3):
        sim.add(
            m=m[i],
            x=y[3 * i],
            y=y[3 * i + 1],
            z=y[3 * i + 2],
            vx=y[9 + 3 * i],
            vy=y[10 + 3 * i],
            vz=y[11 + 3 * i],
        )
    sim.dt = 1e-4 * np.sign(dt)
    sim.integrate(dt, exact_finish_time=1)
    return np.array(
        [[p.x, p.y, p.z] for p in sim.particles[:3]]
        + [[p.vx, p.vy, p.vz] for p in sim.particles[:3]]
    ).ravel()


def newton_relative(y, m, G, T, c):
    """Plain Newton in positions relative to body c, so a close pair containing c
    suffers no cancellation.  Needed for grazing orbits; not regularised."""
    a, b = [k for k in range(3) if k != c]
    x, v = y[:9].reshape(3, 3), y[9:].reshape(3, 3)
    cube = lambda d: np.linalg.norm(d) ** 3

    def rhs(t, w):
        A, B = w[:3], w[3:6]
        ac = G * (m[a] * A / cube(A) + m[b] * B / cube(B))
        return np.concatenate(
            (
                w[6:],
                -G * m[c] * A / cube(A) + G * m[b] * (B - A) / cube(B - A) - ac,
                -G * m[c] * B / cube(B) + G * m[a] * (A - B) / cube(A - B) - ac,
            )
        )

    s = integrate(
        rhs,
        (0, T),
        np.concatenate((x[a] - x[c], x[b] - x[c], v[a] - v[c], v[b] - v[c])),
        rtol=1e-13,
        atol=1e-30,
    )
    X, V = np.zeros((3, 3)), np.zeros((3, 3))
    X[a], X[b], V[a], V[b] = s.y[:, -1].reshape(4, 3)
    return to_com(X, V, m)


# ---------------------------------------------------------------------------
# Own regularised three-chart model.  z=(u1,u2,t,P1,P2,pt)
# ---------------------------------------------------------------------------
def K_reg(z, mloc, G, mu_bug=0.0, cross=1.0):
    """Regularised Hamiltonian.  mu_bug/cross exist only for negative controls."""
    u1, u2, P1, P2, pt = z[:4], z[4:8], z[9:13], z[13:17], z[17]
    ma, mb, mc = mloc
    mu1 = ma * mc / (ma + mc) * (1 - mu_bug) + ma * mb / (ma + mb) * mu_bug
    mu2 = mb * mc / (mb + mc)
    r1, r2 = u1 @ u1, u2 @ u2
    D = jnp.array(X_own(u1)) - jnp.array(X_own(u2))
    r3 = jnp.sqrt(D @ D)
    A1, A2 = jnp.array(L3(u1)) @ P1, jnp.array(L3(u2)) @ P2
    F = (
        r2 * (P1 @ P1 / (8 * mu1) - G * ma * mc)
        + r1 * (P2 @ P2 / (8 * mu2) - G * mb * mc)
        + cross * (A1 @ A2) / (4 * mc)
        + pt * r1 * r2
    )
    return r3 * F - G * ma * mb * r1 * r2


def _field(z, mloc, G, mu_bug=0.0, cross=1.0, clock_bug=0.0):
    g = jax.grad(K_reg)(z, mloc, G, mu_bug, cross)
    out = jnp.concatenate((g[9:], -g[:9]))
    r1, r2 = z[:4] @ z[:4], z[4:8] @ z[4:8]  # clock_bug: dt/ds=r1*r2 (r3 forgotten)
    return out.at[8].set(out[8] * (1 - clock_bug) + clock_bug * r1 * r2)


def to_chart(y, m, G, chart, angles=(0.0, 0.0), t=0.0, pt=None):
    a, b, c = CHARTS[chart]
    x, p = y[:9].reshape(3, 3), m[:, None] * y[9:].reshape(3, 3)
    u1, P1 = lift(x[a] - x[c], p[a], angles[0])
    u2, P2 = lift(x[b] - x[c], p[b], angles[1])
    return np.concatenate(
        (u1, u2, [t], P1, P2, [-energy(y, m, G) if pt is None else pt])
    )


def from_chart(z, m, chart):
    a, b, c = CHARTS[chart]
    X1, X2 = np.array(X_own(z[:4])), np.array(X_own(z[4:8]))
    W1 = np.array(L3(z[:4])) @ z[9:13] / (2 * z[:4] @ z[:4])
    W2 = np.array(L3(z[4:8])) @ z[13:17] / (2 * z[4:8] @ z[4:8])
    x, p = np.zeros((3, 3)), np.zeros((3, 3))
    x[a], x[b], p[a], p[b], p[c] = X1, X2, W1, W2, -W1 - W2
    return to_com(x, p / m[:, None], m)


def distances(z):
    D = np.array(X_own(z[:4])) - np.array(X_own(z[4:8]))
    return z[:4] @ z[:4], z[4:8] @ z[4:8], np.linalg.norm(D)


def flow_s(z, m, G, chart, ds, events=None, must_stop=False, **bug):
    """Advance the regularised system by fictitious time ds."""
    ml = jnp.array(m[list(CHARTS[chart])])
    return integrate(
        lambda s, w: field(w, ml, G, **bug),
        (0, ds),
        z,
        must_stop=must_stop,
        rtol=RTOL,
        atol=ATOL,
        events=events,
    )


def flow_to_time(z, m, G, chart, target, **bug):
    """Advance until physical time reaches about target (the actual t is in z[8])."""
    ev = lambda s, w: w[8] - target
    ev.terminal = True
    return flow_s(
        z, m, G, chart, 1e4 * np.sign(target - z[8]), events=ev, must_stop=True, **bug
    ).y[:, -1]


def random_state(rng, spread=1.0):
    """Spatial barycentric state with every pair separation > 0.5."""
    m = rng.uniform(0.4, 2.5, 3)
    while True:
        x = spread * rng.normal(size=(3, 3))
        if min(np.linalg.norm(x[i] - x[j]) for i, j in ((0, 1), (1, 2), (0, 2))) > 0.5:
            break
    return m, float(rng.uniform(0.6, 1.5)), to_com(x, 0.5 * rng.normal(size=(3, 3)), m)


# ---------------------------------------------------------------------------
# A. Exact algebra
# ---------------------------------------------------------------------------
def section_a():
    zero = lambda M: all(
        sp.simplify(sp.together(sp.expand(e))) == 0 for e in sp.Matrix(M)
    )

    # A1 Jacobi coordinates with symbolic masses
    m1, m2, m3 = sp.symbols("m1:4", positive=True)
    M, m12 = m1 + m2 + m3, m1 + m2
    A = sp.Matrix([[m1 / M, m2 / M, m3 / M], [-1, 1, 0], [-m1 / m12, -m2 / m12, 1]])
    mu, nu = m1 * m2 / m12, m3 * m12 / M
    # momenta (P,p_rho,p_lam) written with velocities, as rows acting on p_i=m_i v_i
    B = sp.Matrix([[1, 1, 1], [-mu / m1, mu / m2, 0], [-nu / m12, -nu / m12, nu / m3]])
    symp = zero(A * B.T - sp.eye(3))
    record(
        "A1_jacobi_symplectic",
        "Jacobi map (R,rho,lam;P,p_rho,p_lam) is canonical",
        "sympy, symbolic positive masses: A*B^T=I for q'=Aq, p'=Bp",
        symp,
        "exact identity",
        symp,
    )
    p = sp.Matrix(sp.symbols("p1:4", real=True))
    P, pr, pl = B * p
    kin = sum(p[i] ** 2 / (2 * m) for i, m in enumerate((m1, m2, m3)))
    q = sp.Matrix(sp.symbols("q1:4", real=True))
    R, rho, lam = A * q
    ok = zero(
        [
            kin - P**2 / (2 * M) - pr**2 / (2 * mu) - pl**2 / (2 * nu),
            lam - m1 / m12 * rho - (q[2] - q[1]),
            -lam - m2 / m12 * rho - (q[0] - q[2]),
        ]
    )
    record(
        "A2_jacobi_hamiltonian",
        "reduced kinetic energy and pair vectors are correct",
        "sympy identity (per Cartesian component)",
        ok,
        "exact identity",
        ok,
    )
    bad = zero([kin - P**2 / (2 * M) - pr**2 / (2 * mu) - pl**2 / (2 * m3)])
    record(
        "A2n_wrong_reduced_mass",
        "outer reduced mass replaced by m3 must fail",
        "same identity",
        f"identity holds: {bad}",
        "must be False",
        not bad,
        "negative_control",
    )

    # A3 central-body pairs
    ma, mb, mc, w1, w2 = sp.symbols("ma mb mc w1 w2", positive=True)
    ok = zero(
        [
            w1**2 / (2 * ma)
            + w2**2 / (2 * mb)
            + (w1 + w2) ** 2 / (2 * mc)
            - w1**2 * (ma + mc) / (2 * ma * mc)
            - w2**2 * (mb + mc) / (2 * mb * mc)
            - w1 * w2 / mc
        ]
    )
    T = sp.Matrix([[1, 0, -1], [0, 1, -1], [ma, mb, mc]])  # X1,X2,(total mass)*R
    Pm = sp.Matrix(
        [
            [1 - ma / (ma + mb + mc), -ma / (ma + mb + mc), -ma / (ma + mb + mc)],
            [-mb / (ma + mb + mc), 1 - mb / (ma + mb + mc), -mb / (ma + mb + mc)],
            [1 / (ma + mb + mc)] * 3,
        ]
    )  # W1,W2,V; equals pa,pb at P=0
    ok = ok and zero(T * Pm.T - sp.eye(3))
    record(
        "A3_central_pairs",
        "chart pairs (ra-rc,pa),(rb-rc,pb) are canonical at P=0 with H stated above",
        "sympy, symbolic masses",
        ok,
        "exact identity",
        ok,
    )

    # A4-A7 KS identities, own convention
    u, V = sp.symbols("u1:5", real=True), sp.symbols("P1:5", real=True)
    r = sum(c * c for c in u)
    X = sp.Matrix(X_own(u))
    J = X.jacobian(u)
    Pv = sp.Matrix(V)
    f = sp.Matrix(fiber(u))
    Xi = (f.T * Pv)[0]
    W = J * Pv / (4 * r)
    ok = (
        zero([X.dot(X) - r**2])
        and zero(J - 2 * sp.Matrix(L3(u)))
        and zero(J * J.T - 4 * r * sp.eye(3))
        and zero(J * f)
    )
    record(
        "A4_ks_position",
        "|x|=|u|^2, J J^T=4|u|^2 I, gauge direction in ker J",
        "sympy polynomial identities",
        ok,
        "exact identity",
        ok,
    )
    ok = zero(Pv - J.T * W - f * Xi / r) and zero(
        [Pv.dot(Pv) - 4 * r * W.dot(W) - Xi**2 / r]
    )
    record(
        "A5_cotangent_formula",
        "P.du=p.dx and |P|^2=4r|p|^2 at Xi=0 (general: remainder Xi*f/r and Xi^2/r)",
        "sympy",
        ok,
        "exact identity",
        ok,
    )

    def pb(a, b):
        return sum(
            sp.diff(a, u[i]) * sp.diff(b, V[i]) - sp.diff(a, V[i]) * sp.diff(b, u[i])
            for i in range(4)
        )

    def brackets(X, W):
        xx = sp.Matrix(3, 3, lambda i, j: pb(X[i], X[j]))
        xw = sp.Matrix(3, 3, lambda i, j: sp.simplify(pb(X[i], W[j])))
        ww = sp.Matrix(3, 3, lambda i, j: sp.simplify(pb(W[i], W[j])))
        return xx, xw, ww

    xx, xw, ww = brackets(X, W)
    ratio = sp.simplify(ww[0, 1] * r**3 / (Xi * X[2]))
    mono = sp.Matrix(
        3,
        3,
        lambda i, j: ratio
        * Xi
        * sum(sp.LeviCivita(i, j, k) * X[k] for k in range(3))
        / r**3,
    )
    ok = zero(xx) and zero(xw - sp.eye(3)) and zero(ww - mono) and ratio.is_number
    record(
        "A6_poisson_brackets",
        "{x,x}=0,{x_i,p_j}=delta_ij,{p_i,p_j}=0 on Xi=0",
        "sympy; off Xi=0 the exact bracket is a monopole term c*Xi*eps_ijk x_k/r^3",
        f"identities {ok}, c={ratio}",
        "exact identity, c a nonzero constant (so Xi=0 is necessary, not decorative)",
        ok and ratio != 0,
    )
    ok = all(zero([pb(Xi, e)]) for e in list(X) + list(W))
    th = sp.symbols("th", real=True)
    rot = lambda w: [sp.cos(th) * w[i] + sp.sin(th) * fiber(w)[i] for i in range(4)]
    Xr = sp.Matrix(X_own(rot(u)))
    Ar = sp.Matrix(L3(rot(u))) * sp.Matrix(rot(V))
    ok = ok and all(
        sp.simplify(sp.expand(e)) == 0
        for e in list(Xr - X) + list(Ar - sp.Matrix(L3(u)) * Pv)
    )
    record(
        "A7_gauge_invariance",
        "x and p are unchanged by the S1 gauge action generated by Xi",
        "sympy, infinitesimal and finite angle",
        ok,
        "exact identity",
        ok,
    )

    # Negative controls on the KS algebra
    Xb = sp.Matrix(
        [
            u[0] ** 2 - u[1] ** 2 - u[2] ** 2 + u[3] ** 2,
            2 * (u[0] * u[1] + u[2] * u[3]),
            X[2],
        ]
    )
    bad = zero([Xb.dot(Xb) - r**2])
    record(
        "A4n_wrong_sign",
        "one flipped sign in the KS map must break |x|=|u|^2",
        "sympy",
        f"identity holds: {bad}",
        "must be False",
        not bad,
        "negative_control",
    )
    _, xwb, _ = brackets(X, J * Pv / (2 * r))
    bad = zero(xwb - sp.eye(3))
    record(
        "A6n_wrong_momentum_factor",
        "p=JP/(2r) instead of JP/(4r) must break {x,p}=1",
        "sympy",
        f"holds: {bad}; bracket diagonal={xwb[0, 0]}",
        "must be False",
        not bad,
        "negative_control",
    )

    # A8: K equals r1 r2 r3 (H+pt) exactly, by random rational points and generic Xi
    rng = np.random.default_rng(1)
    worst, worst_xi = 0, 0
    Q = lambda: sp.Rational(int(rng.integers(-9, 10)) or 1, int(rng.integers(1, 8)))
    for n in range(12):
        a1, a2, b1, b2 = ([Q() for _ in range(4)] for _ in range(4))
        if n < 8:  # impose Xi=0 exactly by removing the fibre component
            for a, b in ((a1, b1), (a2, b2)):
                c = sum(x * y for x, y in zip(fiber(a), b)) / sum(x * x for x in a)
                b[:] = [y - c * x for x, y in zip(fiber(a), b)]
        Ma, Mb, Mc, G, pt, r3 = (
            abs(Q()),
            abs(Q()),
            abs(Q()),
            abs(Q()),
            Q(),
            sp.symbols("r3", positive=True),
        )
        r1, r2 = sum(x * x for x in a1), sum(x * x for x in a2)
        A1, A2 = sp.Matrix(L3(a1)) * sp.Matrix(b1), sp.Matrix(L3(a2)) * sp.Matrix(b2)
        W1, W2 = A1 / (2 * r1), A2 / (2 * r2)
        H = (
            W1.dot(W1) / (2 * Ma)
            + W2.dot(W2) / (2 * Mb)
            + (W1 + W2).dot(W1 + W2) / (2 * Mc)
            - G * (Ma * Mc / r1 + Mb * Mc / r2 + Ma * Mb / r3)
        )
        i1, i2 = Ma * Mc / (Ma + Mc), Mb * Mc / (Mb + Mc)
        K = (
            r3
            * (
                r2 * (sum(x * x for x in b1) / (8 * i1) - G * Ma * Mc)
                + r1 * (sum(x * x for x in b2) / (8 * i2) - G * Mb * Mc)
                + A1.dot(A2) / (4 * Mc)
                + pt * r1 * r2
            )
            - G * Ma * Mb * r1 * r2
        )
        d = sp.expand(K - r1 * r2 * r3 * (H + pt))
        if n < 8:
            worst += d != 0
        else:
            worst_xi += d != 0
    record(
        "A8_regularised_hamiltonian",
        "K has no 1/r1,1/r2 and equals r1 r2 r3 (H+pt) on Xi=0",
        "exact rational arithmetic, 8 random points (r3 symbolic)",
        f"mismatches {worst}/8",
        "0/8",
        worst == 0,
    )
    record(
        "A8n_nonzero_xi",
        "with Xi!=0 the same identity must fail",
        "exact rationals, 4 points",
        f"mismatches {worst_xi}/4",
        "4/4",
        worst_xi == 4,
        "negative_control",
    )


# ---------------------------------------------------------------------------
# B/C. Regularised dynamics against Newton (REBOUND IAS15)
# ---------------------------------------------------------------------------
def b_rng(stage):
    """Generator for the B/C checks.  The stages share one random stream; replaying the
    draws of the earlier stages lets them run in separate processes on the same states.
    """
    rng = np.random.default_rng(20261223)
    if stage >= 1:  # draws of b1_generic
        for _ in range(12):
            random_state(rng)
            rng.uniform(-3, 3, 2)
    if stage >= 2:  # draws of c1_clock
        for _ in range(6):
            random_state(rng)
            rng.uniform(-3, 3, (3, 2))
    if stage >= 3:  # draws of b2_passage
        rng.normal(size=30)
    return rng


def b1_generic():
    """B1: generic trajectories in each chart, with five deliberately wrong variants."""
    rng = b_rng(0)
    worst, tmin, wE = 0, 9, 0
    bugs = {
        "wrong_reduced_mass": dict(mu_bug=1.0),
        "missing_cross_term": dict(cross=0.0),
        "wrong_sundman_factor": dict(clock_bug=1.0),
    }
    best = {k: np.inf for k in list(bugs) + ["nonzero_xi", "off_energy_shell"]}
    short = dict.fromkeys(best, 0)

    def flow_to(z, target, s_max, m, G, chart, **bug):
        reached = lambda s, w: w[8] - target
        reached.terminal = True
        return flow_s(z, m, G, chart, s_max, events=reached, **bug)

    for n in range(12):
        m, G, y0 = random_state(rng)
        chart = list(CHARTS)[n % 3]
        z0 = to_chart(y0, m, G, chart, rng.uniform(-3, 3, 2))
        z = flow_to_time(z0, m, G, chart, 1.5)
        ref = ias15(y0, m, G, z[8])
        worst = hi(worst, scaled(from_chart(z, m, chart), ref))
        tmin = lo(tmin, z[8])
        wE = hi(wE, abs(energy(from_chart(z, m, chart), m, G) / energy(y0, m, G) - 1))
        if n < 6:
            good = flow_to(z0, 1.0, 1e4, m, G, chart)
            fibre, shifted = z0.copy(), z0.copy()
            f = np.array(fiber(z0[:4]))
            fibre[9:13] += 0.3 * f / (f @ f)
            shifted[17] += 0.3
            variants = [(k, z0, bug) for k, bug in bugs.items()]
            variants += [("nonzero_xi", fibre, {}), ("off_energy_shell", shifted, {})]
            for k, start, bug in variants:
                sol = flow_to(start, 1.0, 20 * good.t[-1], m, G, chart, **bug)
                zb = sol.y[:, -1]
                short[k] += sol.status != 1
                best[k] = lo(
                    best[k], scaled(from_chart(zb, m, chart), ias15(y0, m, G, zb[8]))
                )
    record(
        "B1_generic_trajectories",
        "regularised flow with dt/ds=r12 r23 r31 projects to Newtonian motion",
        "12 random spatial states (unequal masses, random G), own DOP853 vs REBOUND IAS15, t>=1.5",
        f"max scaled state error {worst:.2e}, energy error {wE:.1e}, min t {tmin:.2f}",
        "error<=1e-8",
        worst <= 1e-8,
        nums=(worst, wE, tmin),
    )
    for k, v in best.items():
        note = (
            " (the state then also leaves the K=0 shell)" if k == "nonzero_xi" else ""
        )
        record(
            f"B1n_{k}",
            f"{k.replace('_', ' ')}{note} must not reproduce Newton",
            "6 states compared with IAS15 at t=1, or at the time reached within 20 times the correct fictitious time",
            f"smallest scaled error {v:.2e}; {short[k]}/6 stalled before t=1",
            ">=1e-4 for every state",
            v >= 1e-4,
            "negative_control",
            (v,),
        )


def c1_clock():
    """C1: same s, three charts -> same t and same physical state."""
    rng = b_rng(1)
    e1 = et = 0
    for n in range(6):
        m, G, y0 = random_state(rng)
        ends = [
            flow_s(to_chart(y0, m, G, c, rng.uniform(-3, 3, 2)), m, G, c, 0.4).y[:, -1]
            for c in CHARTS
        ]
        ys = [from_chart(z, m, c) for z, c in zip(ends, CHARTS)]
        e1 = hi(e1, scaled(ys[1], ys[0]), scaled(ys[2], ys[0]))
        et = hi(et, abs(ends[1][8] - ends[0][8]), abs(ends[2][8] - ends[0][8]))
    record(
        "C1_one_clock_three_charts",
        "one time law: equal s gives equal t and equal state in all charts",
        "6 random states flowed for s=0.4 in each chart",
        f"state {e1:.1e}, time {et:.1e}",
        "both<=1e-9",
        hi(e1, et) <= 1e-9,
        nums=(e1, et),
    )


def b2_passage():
    """B2-B8: isolated binary collision in all three channels."""
    rng = b_rng(2)
    stats = dict(E=0, L=0, two=0, scal=0, amax=np.inf, zmax=0, rmin=0)
    newton, conv_slope, conv_last, av_slope, av_slope4, av_last, near, thru = (
        [],
        [],
        [],
        [],
        [],
        [],
        [],
        [],
    )
    passes, refE, newton_failed = [], 0.0, []
    for chart, (a, b, c) in CHARTS.items():
        m, G = np.array([1.0, 0.7, 1.6]), 1.1
        ml = m[[a, b, c]]
        X2 = rng.normal(size=3)
        X2 *= 1.4 / np.linalg.norm(X2)
        u2, P2 = lift(X2, 0.4 * rng.normal(size=3))
        d = rng.normal(size=4)
        mu1, k1 = ml[0] * ml[2] / (ml[0] + ml[2]), G * ml[0] * ml[2]
        P1 = d / np.linalg.norm(d) * np.sqrt(8 * mu1 * k1)  # K=0 at u1=0
        zc = np.concatenate((np.zeros(4), u2, [0.0], P1, P2, [1.3]))
        pre = flow_to_time(zc, m, G, chart, -0.15)
        y0, t0 = from_chart(pre, m, chart), pre[8]
        i, j = a, c  # colliding bodies
        other = next(
            k
            for k in CHARTS
            if k != chart
            and {i, j} in ({CHARTS[k][0], CHARTS[k][2]}, {CHARTS[k][1], CHARTS[k][2]})
        )
        posts = []
        for ch in (chart, other):  # both charts that regularise the pair
            z0 = to_chart(y0, m, G, ch, (0.9, -0.4), t0)
            sol = flow_s(z0, m, G, ch, 2.0 * abs(_s_at(zc, pre, m, G, chart)))
            posts.append(sol.y[:, -1])
            k = 0 if CHARTS[ch][0] in (i, j) and CHARTS[ch][2] in (i, j) else 4
            rr = np.sum(sol.y[k : k + 4] ** 2, axis=0)
            q0 = sol.y[k : k + 4, 0]
            passes.append(
                float(sol.y[k : k + 4, -1] @ q0) < 0
            )  # spinor went through the origin
            f = np.array(
                [
                    np.linalg.norm(
                        np.asarray(field(w, jnp.array(m[list(CHARTS[ch])]), G))
                    )
                    for w in sol.y.T
                ]
            )
            stats["zmax"] = hi(stats["zmax"], f.max() / f.min())
            fine = np.where(rr > 1e-3)[0]
            E0, L0 = energy(y0, m, G), ang_mom(y0, m)
            for w in sol.y.T[fine]:
                yy = from_chart(w, m, ch)
                stats["E"] = hi(stats["E"], abs(energy(yy, m, G) - E0) / hi(1, abs(E0)))
                stats["L"] = hi(stats["L"], np.max(np.abs(ang_mom(yy, m) - L0)))
        y1, t1 = from_chart(posts[0], m, chart), posts[0][8]
        stats["two"] = hi(
            stats["two"],
            scaled(from_chart(posts[1], m, other), y1),
            abs(posts[1][8] - t1),
        )
        # universal collision law r=(9GM/2)^(1/3)|t|^(2/3) and Newtonian blow-up
        for sgn in (-1, 1):
            zs = flow_to_time(zc, m, G, chart, sgn * 1e-7)
            law = (4.5 * G * (m[i] + m[j])) ** (1 / 3) * abs(zs[8]) ** (2 / 3)
            stats["scal"] = hi(stats["scal"], abs(distances(zs)[0] / law - 1))
            stats["amax"] = lo(
                stats["amax"],
                np.max(np.abs(newton_rhs(from_chart(zs, m, chart), m, G)[9:])),
            )

        # plain Newton in Cartesian coordinates from the same pre-collision state
        try:
            with np.errstate(all="ignore"):
                s = integrate(
                    lambda t, w: newton_rhs(w, m, G),
                    (t0, t1),
                    y0,
                    budget=60000,
                    rtol=1e-12,
                    atol=1e-14,
                )
            newton.append(scaled(s.y[:, -1], y1))
        except FlowError as exc:
            newton_failed.append(str(exc))

        # near misses: kick the relative velocity sideways by delta, integrate with plain Newton
        x0, v0 = y0[:9].reshape(3, 3), y0[9:].reshape(3, 3)
        rel = x0[i] - x0[j]
        e = np.cross(rel, [0.3, -0.5, 0.8])
        e /= np.linalg.norm(e)
        dirs = (e, np.cross(rel / np.linalg.norm(rel), e))
        ds = np.array([1e-2, 3e-3, 1e-3, 3e-4])

        def kicked(vec):
            v = v0.copy()
            v[i] += vec * m[j] / (m[i] + m[j])
            v[j] -= vec * m[i] / (m[i] + m[j])
            return np.concatenate((x0.ravel(), v.ravel()))

        averaged = []
        for dvec in dirs:
            plus = [newton_relative(kicked(h * dvec), m, G, t1 - t0, j) for h in ds]
            minus = [newton_relative(kicked(-h * dvec), m, G, t1 - t0, j) for h in ds]
            refE = hi(
                [refE]
                + [
                    abs(energy(w, m, G) / energy(kicked(h * dvec), m, G) - 1)
                    for w, h in (*zip(plus, ds), *zip(minus, -ds))
                ]
            )
            single = [scaled(w, y1) for w in plus]
            mean = [scaled((w + q) / 2, y1) for w, q in zip(plus, minus)]
            conv_slope.append(np.polyfit(np.log(ds), np.log(single), 1)[0])
            conv_last.append(single[-1])
            av_slope.append(np.polyfit(np.log(ds[:3]), np.log(mean[:3]), 1)[0])
            av_last.append(mean[-1])
            av_slope4.append(np.polyfit(np.log(ds), np.log(mean), 1)[0])
            averaged.append((plus[-1] + minus[-1]) / 2)
            zz = flow_s(
                to_chart(kicked(1e-2 * dvec), m, G, chart, (0.2, 0.1), t0),
                m,
                G,
                chart,
                2.0 * abs(_s_at(zc, pre, m, G, chart)),
            ).y[:, -1]
            near.append(
                scaled(
                    from_chart(zz, m, chart),
                    ias15(kicked(1e-2 * dvec), m, G, zz[8] - t0),
                )
            )
            # deliberately wrong continuation: bodies pass through each other
            w = y1.copy()
            for off in (0, 9):
                p_, q_ = (
                    w[off + 3 * i : off + 3 * i + 3].copy(),
                    w[off + 3 * j : off + 3 * j + 3].copy(),
                )
                cm, rl = (m[i] * p_ + m[j] * q_) / (m[i] + m[j]), p_ - q_
                w[off + 3 * i : off + 3 * i + 3] = cm - rl * m[j] / (m[i] + m[j])
                w[off + 3 * j : off + 3 * j + 3] = cm + rl * m[i] / (m[i] + m[j])
            thru.append(scaled(plus[-1], w))
        _PASSAGES.append(
            (
                chart,
                m,
                G,
                y0,
                t0,
                y1,
                t1,
                i,
                j,
                2.0 * abs(_s_at(zc, pre, m, G, chart)),
                averaged,
            )
        )

    record(
        "B2_passage_all_channels",
        "passage at bounded speed through an isolated binary collision, all 3 channels",
        "Cartesian pre-collision states (t=-0.15) lifted to both regularising charts, integrated to t=+0.15",
        f"spinor crossed the origin {sum(passes)}/6; max/min |dz/ds| along path {stats['zmax']:.1f}; "
        f"two charts agree to {stats['two']:.1e}",
        "6/6 crossings, speed ratio<=100, chart agreement<=1e-8",
        all(passes)
        and len(passes) == 6
        and stats["zmax"] <= 100
        and stats["two"] <= 1e-8,
        nums=(stats["zmax"], stats["two"]),
    )
    record(
        "B3_conservation",
        "energy and angular momentum continuous across the collision",
        "Cartesian E and L recomputed from projected states with r>1e-3 on both sides",
        f"max dE/E {stats['E']:.1e}, max dL {stats['L']:.1e}",
        "both<=1e-9",
        hi(stats["E"], stats["L"]) <= 1e-9,
        nums=(stats["E"], stats["L"]),
    )
    record(
        "B4_collision_law",
        "passage obeys the leading-order asymptotic law r=(9GM/2)^(1/3)|t|^(2/3)",
        "at t=+-1e-7 in each channel",
        f"max rel deviation {stats['scal']:.1e}; Newtonian acceleration there >= {stats['amax']:.1e}",
        "deviation<=1e-3 and acceleration>=1e6",
        stats["scal"] <= 1e-3 and stats["amax"] >= 1e6,
        nums=(stats["scal"], stats["amax"]),
    )
    record(
        "B5_newton_breaks",
        "unregularised Newton integration cannot carry the same states through",
        "own DOP853 (rtol 1e-12, 60000 evaluations max) on the 3 pre-collision states",
        f"{len(newton_failed)}/3 failed ({'; '.join(sorted(set(re.sub(' at indep.*', '', s) for s in newton_failed))) or '-'}); "
        f"final-state errors of the others {[f'{v:.1e}' for v in newton]}",
        "every run fails or has error>=1e-3",
        len(newton_failed) + sum(v >= 1e-3 for v in newton) == 3,
        nums=newton,
    )
    record(
        "B6_limit_of_near_misses",
        "passage is the limit of near-miss Newtonian orbits",
        "plain Newton in relative coordinates, sideways kick delta=1e-2..3e-4, two directions x 3 channels",
        f"error ~ delta^p, p in [{lo(conv_slope):.2f},{hi(conv_slope):.2f}]; error at 3e-4 <= {hi(conv_last):.1e}; "
        f"reference energy error {refE:.1e}",
        "0.9<=p<=1.1, last error<=1e-2, reference energy error<=1e-5",
        refE <= 1e-5
        and lo(conv_slope) >= 0.9
        and hi(conv_slope) <= 1.1
        and hi(conv_last) <= 1e-2,
        nums=(refE, *conv_slope, *conv_last),
    )
    record(
        "B7_limit_symmetric",
        "same limit from opposite sides (mean of +-delta removes the linear term)",
        "orbits of B6 averaged over +-delta; p fitted to the three largest kicks only (1e-2, 3e-3, 1e-3)",
        f"p in [{lo(av_slope):.2f},{hi(av_slope):.2f}] (all four kicks: [{lo(av_slope4):.2f},{hi(av_slope4):.2f}], "
        f"no criterion); error at 3e-4 <= {hi(av_last):.1e}",
        "three-kick p>=1.7 and last error<=1e-4",
        lo(av_slope) >= 1.7 and hi(av_last) <= 1e-4,
        nums=(*av_slope, *av_last),
    )
    record(
        "B8_near_miss_flow",
        "regularised flow equals Newton on close near-misses (delta=1e-2)",
        "6 kicked states, regularised vs IAS15",
        f"max scaled error {hi(near):.1e}",
        "<=1e-7",
        hi(near) <= 1e-7,
        nums=near,
    )
    record(
        "B6n_pass_through",
        "wrong continuation (bodies tunnel instead of rebounding) must be rejected",
        "compare the 3e-4 near miss with the mirrored outcome",
        f"min error {lo(thru):.2f}",
        ">=0.1",
        lo(thru) >= 0.1,
        "negative_control",
        thru,
    )


def c2_pythagorean():
    """C2, C3: Burrau's 3-4-5 problem."""
    m, y0 = np.array([3.0, 4.0, 5.0]), np.array(PYTHAGOREAN, float)
    y10, t10, sw10 = atlas_run(y0, m, 1.0, 10.0)
    err = scaled(y10, ias15(y0, m, 1.0, t10))
    record(
        "C2_pythagorean",
        "atlas follows Newton through repeated close encounters",
        "Burrau 3-4-5 problem, own atlas vs IAS15 at t=10",
        f"error {err:.1e}, {sw10} chart switches needed",
        "error<=1e-6",
        err <= 1e-6,
        nums=(err,),
    )
    y70, t70, sw70 = atlas_run(y0, m, 1.0, 70.0)
    x, v = y70[:9].reshape(3, 3), y70[9:].reshape(3, 3)
    e12 = 0.5 * np.sum((v[1] - v[2]) ** 2) - 9.0 / np.linalg.norm(x[1] - x[2])
    cm, vc = (4 * x[1] + 5 * x[2]) / 9, (4 * v[1] + 5 * v[2]) / 9
    eout = 0.5 * np.sum((v[0] - vc) ** 2) - 12.0 / np.linalg.norm(x[0] - cm)
    dE = abs(energy(y70, m, 1.0) / energy(y0, m, 1.0) - 1)
    record(
        "C3_pythagorean_outcome",
        "known outcome: mass 3 escapes, masses 4 and 5 stay bound",
        "own atlas to t=70; outcome of Szebehely & Peters 1967 cited from memory, paper not consulted",
        f"binary energy {e12:.2f}, escaper energy {eout:.2f}, dE/E {dE:.1e}, {sw70} switches",
        "binary<0, escaper>0, dE/E<=1e-8",
        e12 < 0 < eout and dE <= 1e-8,
        nums=(e12, eout, dE),
    )


def c2b_switching():
    """C2b: twelve random systems that need chart switches."""
    worst, total = 0.0, 0
    for m_, G_, y_ in ensemble():
        ye, te, ns = atlas_run(y_, m_, G_, 10.0)
        worst, total = hi(worst, scaled(ye, ias15(y_, m_, G_, te))), total + ns
    record(
        "C2b_chart_switching",
        "trajectories that cross chart overlaps mid-flight still follow Newton",
        "12 random spatial systems to t=10, own atlas vs IAS15",
        f"max error {worst:.1e}, {total} mid-flight switches",
        "error<=1e-6 and >=5 switches",
        worst <= 1e-6 and total >= 5,
        nums=(worst,),
    )


def c4_transitions():
    """C4, C5: own chart transitions keep the physical point and are canonical on Xi=0."""
    rng = b_rng(3)
    e_state = e_rate = e_pb = 0.0
    bad_pb = np.inf
    for n in range(20):
        m, G, y0 = random_state(rng)
        zs = {c: to_chart(y0, m, G, c, rng.uniform(-3, 3, 2)) for c in CHARTS}
        rates = [np.prod(distances(z)) for z in zs.values()]
        e_rate = hi(e_rate, np.ptp(rates) / rates[0])
        for c, z in zs.items():
            e_state = hi(e_state, scaled(from_chart(z, m, c), y0))
            w = np.delete(z, [8, 17])
            e_pb = hi(e_pb, _pb_defect(w, c))
            f = np.array(fiber(w[:4]))
            w = w.copy()
            w[8:12] += 0.3 * f / (f @ f)
            bad_pb = lo(bad_pb, _pb_defect(w, c))
    record(
        "C4_transitions",
        "chart overlaps give the same physical state and clock",
        "20 random states x 3 charts, random gauges",
        f"state {e_state:.1e}, clock {e_rate:.1e}",
        "both<=1e-12",
        hi(e_state, e_rate) <= 1e-12,
        nums=(e_state, e_rate),
    )
    record(
        "C5_transitions_canonical",
        "transitions between this file's own charts are canonical on the Xi=0 quotient (project charts: D8b)",
        "Jacobian D of every chart -> common (central-3) physical pairs, D J D^T = J",
        f"max defect {e_pb:.1e}",
        "<=1e-10",
        e_pb <= 1e-10,
        nums=(e_pb,),
    )
    record(
        "C5n_nonzero_xi",
        "same test off Xi=0 must fail",
        "Xi1=0.3",
        f"min defect {bad_pb:.1e}",
        ">=1e-4",
        bad_pb >= 1e-4,
        "negative_control",
        (bad_pb,),
    )


_PASSAGES: list = []
PYTHAGOREAN = [1, 3, 0, -2, -1, 0, 1, -1, 0] + [0] * 9


def _s_at(zc, pre, m, G, chart):
    """Fictitious time between the collision point and the pre-collision state."""
    ev = lambda s, w: w[8] - pre[8]
    ev.terminal = True
    return flow_s(zc, m, G, chart, -1e4, events=ev, must_stop=True).t[-1]


def _to_common(w, order):
    X = [jnp.array(X_own(w[k : k + 4])) for k in (0, 4)]
    Wm = [
        jnp.array(L3(w[k : k + 4]))
        @ w[k + 8 : k + 12]
        / (2 * w[k : k + 4] @ w[k : k + 4])
        for k in (0, 4)
    ]
    a, b, c = order
    pos = {a: X[0], b: X[1], c: jnp.zeros(3)}
    mom = {a: Wm[0], b: Wm[1], c: -Wm[0] - Wm[1]}
    return jnp.concatenate((pos[0] - pos[2], pos[1] - pos[2], mom[0], mom[1]))


if IMPORT_ERROR is None:
    field = jax.jit(_field)
    _jac = {
        c: jax.jit(jax.jacfwd(lambda w, o=o: _to_common(w, o)))
        for c, o in CHARTS.items()
    }


def _canon(n):
    return np.block([[np.zeros((n, n)), np.eye(n)], [-np.eye(n), np.zeros((n, n))]])


def _pb_defect(w, chart):
    D = np.asarray(_jac[chart](w))
    return float(np.max(np.abs(D @ _canon(8) @ D.T - _canon(6))))


def ensemble():
    """Twelve slow-start random systems shared by the own-atlas and project-atlas tests."""
    rng = np.random.default_rng(4242)
    for _ in range(12):
        m, G, y = random_state(rng)
        y[9:] *= 0.5
        yield m, G, y


def atlas_run(y, m, G, T):
    """Own atlas driver: switch when the unregularised edge is clearly the shortest."""
    t, switches, chart = 0.0, 0, None
    while t < T * (1 - 1e-12):
        x = y[:9].reshape(3, 3)
        dist = {c: np.linalg.norm(x[o[0]] - x[o[1]]) for c, o in CHARTS.items()}
        new = max(dist, key=dist.get)  # longest edge is the unregularised one
        if chart is not None:
            switches += 1
            if new == chart or switches > MAX_SWITCHES:
                raise FlowError(
                    f"chart switching failed at t={t:.6g} after {switches} requests"
                )
        chart = new
        z = to_chart(y, m, G, chart, t=t)
        done = lambda s, w: w[8] - T
        done.terminal = True

        def edge(s, w):
            r = distances(w)
            return r[2] - 0.6 * min(r[0], r[1])

        edge.terminal, edge.direction = True, -1
        sol = flow_s(z, m, G, chart, 1e4, events=[done, edge], must_stop=True)
        y, t = from_chart(sol.y[:, -1], m, chart), sol.y[8, -1]
        if sol.t_events[0].size:  # reached time T
            break
    return y, t, switches


# ---------------------------------------------------------------------------
# D. The project's functions as the object under test
# ---------------------------------------------------------------------------
def x_doc(q):
    """Position map as documented by the project (definition only)."""
    a, b, c, d = q
    return jnp.array(
        [2 * (a * c + b * d), 2 * (a * d - b * c), a * a + b * b - c * c - d * d]
    )


def cot_doc(qQ):
    q, Q = qQ[:4], qQ[4:]
    return jnp.concatenate((x_doc(q), jax.jacfwd(x_doc)(q) @ Q / (4 * q @ q)))


def K_pullback(z, mloc, G):
    """r12 r23 r31 (H_inertial+pt) evaluated directly in inertial variables."""
    s1, s2 = cot_doc(jnp.concatenate((z[:4], z[9:13]))), cot_doc(
        jnp.concatenate((z[4:8], z[13:17]))
    )
    ma, mb, mc = mloc
    n = lambda v: jnp.sqrt(v @ v)
    r1, r2, r3 = n(s1[:3]), n(s2[:3]), n(s1[:3] - s2[:3])
    pc = -s1[3:] - s2[3:]
    H = (
        s1[3:] @ s1[3:] / (2 * ma)
        + s2[3:] @ s2[3:] / (2 * mb)
        + pc @ pc / (2 * mc)
        - G * (ma * mc / r1 + mb * mc / r2 + ma * mb / r3)
    )
    return r1 * r2 * r3 * (H + z[17])


def xi_doc(q, Q):
    """Momentum map of the project's documented circle action."""
    return q[0] * Q[1] - q[1] * Q[0] + q[2] * Q[3] - q[3] * Q[2]


def rot_doc(z, angles):
    """The two circle actions on z=(q1,q2,t,P1,P2,pt), in the project's documented convention."""
    z = np.array(z)
    for angle, starts in zip(angles, ((0, 2, 9, 11), (4, 6, 13, 15))):
        c, s = np.cos(angle), np.sin(angle)
        for k in starts:
            z[k : k + 2] = c * z[k] - s * z[k + 1], s * z[k] + c * z[k + 1]
    return z


def inertial_doc(w, chart, m):
    """Inertial state of a project chart vector, read with the transcribed KS map only."""
    a, b, c = CHARTS[chart]
    s1 = np.asarray(cot_doc(jnp.array(np.concatenate((w[:4], w[9:13])))))
    s2 = np.asarray(cot_doc(jnp.array(np.concatenate((w[4:8], w[13:17])))))
    x, p = np.zeros((3, 3)), np.zeros((3, 3))
    x[a], x[b], p[a], p[b], p[c] = s1[:3], s2[:3], s1[3:], s2[3:], -s1[3:] - s2[3:]
    return to_com(x, p / m[:, None], m)


def leaf_map(w):
    """(rho,lam,p_rho,p_lam) -> (r,x,y,pr,px,py,ell_body), own body frame."""
    rho, lam, u, v = w.reshape(4, 3)
    r = jnp.sqrt(rho @ rho)
    e1 = rho / r
    perp = lam - (lam @ e1) * e1
    y = jnp.sqrt(perp @ perp)
    e2 = perp / y
    e3 = jnp.cross(e1, e2)
    ell = jnp.cross(rho, u) + jnp.cross(lam, v)
    return jnp.array(
        [r, lam @ e1, y, u @ e1, v @ e1, v @ e2, ell @ e1, ell @ e2, ell @ e3]
    )


def H_jac(w, m, G):
    rho, lam, u, v = w.reshape(4, 3)
    m1, m2, m3 = m
    n = lambda a: jnp.sqrt(a @ a)
    return (
        u @ u * (m1 + m2) / (2 * m1 * m2)
        + v @ v * (m1 + m2 + m3) / (2 * m3 * (m1 + m2))
        - G
        * (
            m1 * m2 / n(rho)
            + m2 * m3 / n(lam - m1 / (m1 + m2) * rho)
            + m1 * m3 / n(lam + m2 / (m1 + m2) * rho)
        )
    )


def jacobi_own(y, m):
    x, v = y[:9].reshape(3, 3), y[9:].reshape(3, 3)
    m12 = m[0] + m[1]
    f = lambda a: (a[1] - a[0], a[2] - (m[0] * a[0] + m[1] * a[1]) / m12)
    (rho, lam), (dr, dl) = f(x), f(v)
    return np.concatenate((rho, lam, m[0] * m[1] / m12 * dr, m[2] * m12 / m.sum() * dl))


def kepler_solution(x0, p0, mu, k, t):
    """Elliptic two-body solution by Kepler's equation and Lagrange f,g functions."""
    v0, GM = p0 / mu, k / mu
    r0 = np.linalg.norm(x0)
    a = 1 / (2 / r0 - v0 @ v0 / GM)
    n, sig = np.sqrt(GM / a**3), x0 @ v0 / np.sqrt(GM * a)
    c0 = 1 - r0 / a
    turns = np.floor(n * t / (2 * np.pi))
    M = n * t - 2 * np.pi * turns  # eccentric-anomaly change D in [0,2pi]
    g = lambda D: D - c0 * np.sin(D) + sig * (1 - np.cos(D)) - M
    lo, hi, D = 0.0, 2 * np.pi, M
    for _ in range(200):  # Newton safeguarded by bisection
        lo, hi = (lo, D) if g(D) > 0 else (D, hi)
        slope = 1 - c0 * np.cos(D) + sig * np.sin(D)
        Dn = D - g(D) / slope if slope > 1e-14 else 0.5 * (lo + hi)
        Dn = Dn if lo <= Dn <= hi else 0.5 * (lo + hi)
        if abs(Dn - D) < 1e-16:
            break
        D = Dn
    r = a * (1 - c0 * np.cos(D) + sig * np.sin(D))
    f = 1 - a / r0 * (1 - np.cos(D))
    gg = (r0 * np.sin(D) / a + sig * (1 - np.cos(D))) / n
    fd = -np.sqrt(GM * a) / (r * r0) * np.sin(D)
    gd = 1 - a / r * (1 - np.cos(D))
    return f * x0 + gg * v0, mu * (fd * x0 + gd * v0)


REPO = (
    Path(__file__).resolve().parents[3]
    if len(Path(__file__).resolve().parents) > 3
    else Path.cwd()
)


@functools.lru_cache(maxsize=1)
def project():
    """The project modules under test, plus the random stream shared by D1-D7 and D11."""
    if str(REPO) not in sys.path:
        sys.path.insert(0, str(REPO))
    from src.python import (
        ks,
        pairwise_ks,
        so3_reduction_v1 as so3,
        threebody_flow as tf,
    )
    from src.python import threebody_reduction as tr, wp2_multi_v1 as wm
    from src.python.n3bp_qualification import InertialState, SystemParameters

    return SimpleNamespace(
        ks=ks,
        pairwise_ks=pairwise_ks,
        so3=so3,
        tf=tf,
        tr=tr,
        wm=wm,
        InertialState=InertialState,
        SystemParameters=SystemParameters,
        rng=np.random.default_rng(777),
        hj=jax.jit(jax.grad(H_jac)),
    )


def project_flow(wm, par, chart, w, span, budget=BUDGET_PROJECT, **options):
    """Integrate the project's own vector field in one chart."""
    return integrate(
        lambda _, z: wm.vector_field(
            wm.MultiKSState.from_vector(chart, z), par
        ).derivative,
        (0, span),
        w,
        budget=budget,
        **options,
    )


def d1_ks():
    """D1: two-body KS map."""
    P = project()
    ks, rng = P.ks, P.rng
    angvec = lambda: rng.uniform(-3, 3)
    e_rt = e_pb = e_fd = 0.0
    for n in range(100):
        x, p = rng.normal(size=3) * 10 ** rng.uniform(-3, 2), rng.normal(size=3)
        st = ks.lift_cotangent(ks.KeplerPhaseState(x, p), angle=angvec())
        z = st.as_vector()
        e_rt = hi(
            e_rt,
            scaled(cot_doc(jnp.array(z)), np.concatenate((x, p))),
            abs(st.xi) / hi(1, np.linalg.norm(z[:4]) * np.linalg.norm(z[4:])),
        )
        if n < 25:
            x = x / np.linalg.norm(x) * rng.uniform(0.3, 3)
            z = ks.lift_cotangent(ks.KeplerPhaseState(x, p), angle=angvec()).as_vector()
            D = np.empty((6, 8))
            for i in range(8):
                h = np.zeros(8)
                h[i] = 1e-5
                f = lambda w: ks.project_cotangent(
                    ks.KSPhaseState(w[:4], w[4:]), require_zero_level=False
                ).as_vector()
                D[:, i] = (f(z + h) - f(z - h)) / 2e-5
            e_fd = hi(e_fd, np.max(np.abs(D @ _canon(4) @ D.T - _canon(3))))
            e_pb = hi(
                e_pb,
                np.max(
                    np.abs(
                        ks.projected_poisson_matrix(ks.KSPhaseState(z[:4], z[4:]))
                        - _canon(3)
                    )
                ),
            )
    record(
        "D1_project_ks_lift",
        "project KS lift/projection are mutually inverse, on Xi=0 and canonical",
        "100 random states, r from 1e-3 to 1e2; brackets of the project map by finite differences and its own Jacobian",
        f"roundtrip/Xi {e_rt:.1e}, FD brackets {e_fd:.1e}, analytic brackets {e_pb:.1e}",
        "<=1e-12, <=1e-6, <=1e-10",
        e_rt <= 1e-12 and e_fd <= 1e-6 and e_pb <= 1e-10,
        nums=(e_rt, e_fd, e_pb),
    )


def d2_kepler():
    """D2: isolated Kepler motion, including radial collision."""
    P = project()
    ks, rng = P.ks, P.rng
    angvec = lambda: rng.uniform(-3, 3)
    worst = wper = wrad = 0.0
    for n in range(30):
        mu, k, e = (
            rng.uniform(0.3, 3),
            rng.uniform(0.3, 3),
            (0.97 * n / 24 if n < 25 else 1.0),
        )
        a = rng.uniform(0.5, 2)
        O = np.linalg.qr(rng.normal(size=(3, 3)))[0]
        rap = a * (1 + e)
        x0 = O[:, 0] * rap
        p0 = mu * np.sqrt(k / mu / a * (1 - e) / (1 + e)) * O[:, 1]
        st = ks.lift_cotangent(ks.KeplerPhaseState(x0, p0), angle=angvec())
        sysm = ks.NegativeEnergyKSSystem(kappa=k, energy=-k / (2 * a), reduced_mass=mu)
        per = 2 * np.pi * np.sqrt(mu * a**3 / k)
        wper = hi(wper, abs(sysm.physical_period(st) / per - 1))
        s = np.array([0.07, 0.21, 0.4, 0.61, 0.83, 1.37]) * sysm.quotient_period()
        ts, xs, ps = sysm.trajectory(st, s)
        for t, xx, pp in zip(ts, xs, ps):
            xr, pr = kepler_solution(x0, p0, mu, k, t)
            err = hi(scaled(xx, xr), scaled(pp, pr))
            if e < 1:
                worst = hi(worst, err)
            else:
                wrad = hi(wrad, err)
    record(
        "D2_project_kepler",
        "project fixed-energy KS oscillator reproduces Kepler motion, e in [0,0.97], and radial collision",
        "25 ellipses + 5 radial (e=1) orbits vs own Kepler-equation solution, 6 epochs over 1.4 periods",
        f"ellipses {worst:.1e}, radial {wrad:.1e}, period {wper:.1e}",
        "<=1e-10, <=1e-10, <=1e-12",
        worst <= 1e-10 and wrad <= 1e-10 and wper <= 1e-12,
        nums=(worst, wrad, wper),
    )


def d3_jacobi():
    """D3: Jacobi reduction and its flow."""
    P = project()
    tr, InertialState, SystemParameters, rng = (
        P.tr,
        P.InertialState,
        P.SystemParameters,
        P.rng,
    )
    tf, hj = P.tf, P.hj
    wsy = wv = wf = wrt = 0.0
    for n in range(40):
        m, G, y = random_state(rng)
        par = SystemParameters(m, G)
        mm = np.concatenate((np.ones(9), np.repeat(m, 3)))
        J = np.column_stack(
            [
                tr.JacobiPhaseState.from_inertial(
                    InertialState(c / mm), par
                ).as_canonical_vector()
                for c in np.eye(18)
            ]
        )
        wsy = hi(wsy, np.max(np.abs(J @ _canon(9) @ J.T - _canon(9))))
        w = jacobi_own(y, m)
        q = tr.reduce_translation(InertialState(y), par)
        wv = hi(wv, scaled(q.quotient.as_canonical_vector(), w))
        wrt = hi(wrt, scaled(q.reconstruct().values, y))
        g = np.asarray(hj(w, m, G))
        fl = tf.canonical_jacobi_flow(q.quotient)
        wf = hi(
            wf,
            scaled(fl.derivative, np.concatenate((g[6:], -g[:6]))),
            scaled(fl.derivative, jacobi_own(newton_rhs(y, m, G), m)),
            scaled(fl.hamiltonian, energy(y, m, G)),
        )
    record(
        "D3_project_jacobi",
        "project Jacobi reduction is canonical, invertible and gives Newton's flow",
        "18x18 matrix of the project map; flow vs own autodiff Hamiltonian and vs pushed-forward Newton, 40 states",
        f"symplectic defect {wsy:.1e}, values {wv:.1e}, roundtrip {wrt:.1e}, flow {wf:.1e}",
        "all<=1e-11",
        hi(wsy, wv, wf, wrt) <= 1e-11,
        nums=(wsy, wv, wf, wrt),
    )


def d4_so3():
    """D4: SO(3) quotient chart."""
    P = project()
    tr, so3, SystemParameters, rng, hj = P.tr, P.so3, P.SystemParameters, P.rng, P.hj
    leafD = jax.jit(jax.jacfwd(leaf_map))
    wt = wc = wh = wfl = 0.0
    ranks, badsign = [], np.inf
    for n in range(40):
        m, G, y = random_state(rng)
        w = jacobi_own(y, m)
        if n >= 25:  # move onto the zero angular momentum leaf
            c = np.asarray(leaf_map(jnp.array(w)))
            lin = lambda uv: np.concatenate(
                (
                    [uv[0], uv[3], uv[4]],
                    np.cross([c[0], 0, 0], uv[:3]) + np.cross([c[1], c[2], 0], uv[3:]),
                )
            )
            uv = np.linalg.solve(
                np.column_stack([lin(b) for b in np.eye(6)]),
                np.concatenate((c[3:6], np.zeros(3))),
            )
            O = np.linalg.qr(rng.normal(size=(3, 3)))[0]
            O[:, 0] *= np.sign(np.linalg.det(O))
            w = np.concatenate(
                (O @ [c[0], 0, 0], O @ [c[1], c[2], 0], O @ uv[:3], O @ uv[3:])
            )
        par = SystemParameters(m, G)
        z, D = np.asarray(leaf_map(jnp.array(w))), np.asarray(leafD(w))
        B = D @ _canon(6) @ D.T
        g = np.asarray(hj(w, m, G))
        tq = tr.TranslationQuotientState(par, *w.reshape(4, 3))
        red = tr.reduce_euclidean(tq.to_inertial(), par)
        wc = hi(
            wc,
            scaled(
                so3.SO3LeafState.from_euclidean_quotient(red.quotient).coordinates, z
            ),
        )
        T = so3.poisson_tensor(z)
        wt = hi(wt, np.max(np.abs(T - B)))
        flip = T.copy()
        flip[6:, 6:] *= -1
        if n < 25:
            badsign = lo(badsign, np.max(np.abs(flip - B)))
        wh = hi(wh, scaled(so3.hamiltonian(z, par), H_jac(jnp.array(w), m, G)))
        wfl = hi(
            wfl,
            scaled(so3.hamiltonian_flow(z, par), D @ np.concatenate((g[6:], -g[:6]))),
        )
        ranks.append((np.linalg.matrix_rank(B, tol=1e-8), 8 if n < 25 else 6))
    record(
        "D4_project_so3_leaf",
        "project 9-coordinate SO(3) quotient: coordinates, Poisson tensor, H and flow",
        "tensor derived here as D J D^T from the 12D canonical bracket; 25 states with L!=0, 15 with L=0",
        f"coords {wc:.1e}, tensor {wt:.1e}, H {wh:.1e}, flow {wfl:.1e}, rank matches "
        f"{sum(a == b for a, b in ranks)}/40",
        "all<=1e-9 and ranks 8 (L!=0) / 6 (L=0) in 40/40",
        hi(wc, wt, wh, wfl) <= 1e-9 and all(a == b for a, b in ranks),
        nums=(wc, wt, wh, wfl),
    )
    record(
        "D4n_wrong_body_sign",
        "opposite sign of the body Lie-Poisson block must be rejected",
        "same comparison",
        f"min defect {badsign:.1e}",
        ">=1e-3",
        badsign >= 1e-3,
        "negative_control",
        (badsign,),
    )


def d5_so3_orbit():
    """D5: integrated quotient flow."""
    P = project()
    so3, SystemParameters = P.so3, P.SystemParameters
    m, G, y = random_state(np.random.default_rng(5))
    par = SystemParameters(m, G)
    z0 = np.asarray(leaf_map(jnp.array(jacobi_own(y, m))))
    s = integrate(
        lambda t, z: so3.hamiltonian_flow(z, par),
        (0, 1.0),
        z0,
        budget=BUDGET_PROJECT,
        rtol=1e-12,
        atol=1e-13,
    )
    e = scaled(s.y[:, -1], leaf_map(jnp.array(jacobi_own(ias15(y, m, G, 1.0), m))))
    record(
        "D5_project_so3_trajectory",
        "integrated quotient flow equals the reduced Newtonian orbit",
        "one spatial orbit to t=1 vs IAS15",
        f"{e:.1e}",
        "<=1e-8",
        e <= 1e-8,
        nums=(e,),
    )


def d6_pairwise():
    """D6: three-pair kinematic KS lift."""
    P = project()
    pairwise_ks, tf, rng = P.pairwise_ks, P.tf, P.rng
    InertialState, SystemParameters = P.InertialState, P.SystemParameters
    wx = wxi = wcl = 0.0
    for n in range(30):
        m, G, y = random_state(rng)
        par = SystemParameters(m, G)
        lifted = pairwise_ks.lift_pairwise_ks(
            InertialState(y), par, angles=rng.uniform(-3, 3, 3)
        )
        fl = tf.pairwise_ks_flow(lifted, par)
        dy = newton_rhs(y, m, G)
        for (i, j), st, d in zip(
            ((0, 1), (1, 2), (2, 0)), lifted.lift.pair_states, fl.pair_derivatives
        ):
            _, tang = jax.jvp(
                cot_doc, (jnp.array(st.as_vector()),), (jnp.array(d.as_vector()),)
            )
            mu = m[i] * m[j] / (m[i] + m[j])
            wx = hi(
                wx,
                scaled(
                    tang,
                    np.concatenate(
                        (
                            dy[3 * j : 3 * j + 3] - dy[3 * i : 3 * i + 3],
                            mu
                            * (dy[9 + 3 * j : 12 + 3 * j] - dy[9 + 3 * i : 12 + 3 * i]),
                        )
                    ),
                ),
            )
        wxi = hi(wxi, np.max(np.abs(fl.xi_derivatives)))
        wcl = hi(
            wcl,
            np.max(np.abs(fl.position_closure_derivative)),
            np.max(np.abs(fl.velocity_closure_derivative)),
            scaled(lifted.reconstruct().values, y),
        )
    record(
        "D6_project_pairwise_lift",
        "project three-pair lift follows Newton, preserves Xi=0 and triangle closure",
        "push-forward of the lifted derivative (autodiff) vs own Newton, 30 states",
        f"flow {wx:.1e}, dXi/dt {wxi:.1e}, closure/roundtrip {wcl:.1e}",
        "all<=1e-11",
        hi(wx, wxi, wcl) <= 1e-11,
        nums=(wx, wxi, wcl),
    )


def d7_multichart():
    """D7, D8: multi-chart model at random states."""
    P = project()
    wm, InertialState, SystemParameters = P.wm, P.InertialState, P.SystemParameters
    rng = P.rng
    gp = jax.jit(jax.grad(K_pullback))
    kp = jax.jit(K_pullback)
    wH = wV = wN = wT = wC = 0.0  # noqa: F841
    bad = np.inf
    for n in range(150):
        m, G, y = random_state(rng)
        par, ch = SystemParameters(m, G), list(CHARTS)[n % 3]
        st = wm.lift_inertial_state(
            InertialState(y), par, ch, angles=rng.uniform(-3, 3, 2)
        )
        fl = wm.vector_field(st, par)
        z = st.as_vector().copy()
        g = float(np.prod(distances(to_chart(y, m, G, ch))))
        wN = hi(
            wN,
            scaled(wm.project_derivative(fl, par), g * newton_rhs(y, m, G)),
            scaled(fl.time_rate, g),
        )
        z[17] += rng.normal()  # leave the energy shell for the identity test
        off = wm.MultiKSState.from_vector(ch, z)
        ml = m[list(CHARTS[ch])]
        gr = np.asarray(gp(z, ml, G))
        wH = hi(wH, scaled(wm.regularized_hamiltonian(off, par), kp(z, ml, G)))
        wV = hi(
            wV,
            scaled(
                wm.vector_field(off, par).derivative, np.concatenate((gr[9:], -gr[:9]))
            ),
        )
        for tgt in CHARTS:
            moved = wm.transition_chart(st, par, tgt, angles=rng.uniform(-3, 3, 2))
            wT = hi(
                wT,
                scaled(wm.project_state(moved, par).values, y),
                abs(wm.global_time_rate(moved) / g - 1),
            )
        gb = np.asarray(
            gp(z, m[list(CHARTS[ch])][[0, 2, 1]], G)
        )  # wrong mass assignment
        bad = lo(
            bad,
            scaled(
                wm.vector_field(off, par).derivative, np.concatenate((gb[9:], -gb[:9]))
            ),
        )
    record(
        "D7_project_multichart_field",
        "project K and its 18-component field equal r12 r23 r31 (H_Newton+pt) pulled back",
        "150 random states, 3 charts; own inertial-energy pull-back differentiated by JAX (not the project's expanded formula)",
        f"K {wH:.1e}, field {wV:.1e}, projected field vs own Newton {wN:.1e}",
        "all<=1e-10",
        hi(wH, wV, wN) <= 1e-10,
        nums=(wH, wV, wN),
    )
    record(
        "D8_project_transitions",
        "project chart transitions preserve physical state and clock",
        "150 states x 3 target charts; canonicity of the project transitions is tested in D8b",
        f"{wT:.1e}",
        "<=1e-11",
        wT <= 1e-11,
        nums=(wT,),
    )
    record(
        "D7n_swapped_masses",
        "wrong mass assignment must be detected by the D7 comparison",
        "150 states",
        f"min error {bad:.1e}",
        ">=1e-4",
        bad >= 1e-4,
        "negative_control",
        (bad,),
    )


def d9_passage():
    """D9, D9b: project field carried through real collisions (needs b2_passage first)."""
    P = project()
    wm, InertialState, SystemParameters = P.wm, P.InertialState, P.SystemParameters
    if len(_PASSAGES) != 3:
        raise RuntimeError("the reference passages of b2_passage are not available")
    e9, xi, limit = 0.0, 0.0, []
    for chart, m, G, y0, t0, y1, t1, i, j, ds, averaged in _PASSAGES:
        par = SystemParameters(m, G)
        for ch in CHARTS:
            if {i, j} == set(CHARTS[ch][:2]):
                continue
            st = wm.lift_inertial_state(
                InertialState(y0),
                par,
                ch,
                angles=(0.4, 1.1),
                physical_time=t0,
                momentum_tolerance=1e-9,
            )
            w = project_flow(wm, par, ch, st.as_vector(), ds, rtol=1e-12, atol=1e-14).y[
                :, -1
            ]
            after = inertial_doc(w, ch, m)
            e9 = hi(e9, scaled(after, y1), abs(w[8] - t1))
            limit += [scaled(after, q) for q in averaged]
            xi = hi(
                xi, np.max(np.abs(wm.MultiKSState.from_vector(ch, w).momentum_maps))
            )
    record(
        "D9_project_collision_passage",
        "project field agrees with this file's own regularised flow through all 3 collision channels",
        "6 runs (3 channels x 2 charts), t=-0.15 to +0.15; code agreement only, the link to Newtonian motion is B6/B7 and D9b",
        f"max difference {e9:.1e}; |Xi| drift {xi:.1e} (no criterion)",
        "difference<=1e-8",
        e9 <= 1e-8,
        nums=(e9, xi),
    )
    record(
        "D9b_project_vs_near_misses",
        "project post-collision state is the limit of near-miss Newtonian orbits",
        "the 6 project runs vs plain Newton with sideways kicks +-3e-4, averaged over the sign, 2 kick directions each",
        f"max difference {hi(limit):.1e} over {len(limit)} comparisons",
        "12 comparisons, difference<=1e-4 (as in B7)",
        len(limit) == 12 and hi(limit) <= 1e-4,
        nums=limit,
    )


def project_atlas(y, m, G, T, start):
    """Project atlas end to end, using only its own lift, switch and projection functions."""
    P = project()
    wm = P.wm
    par = P.SystemParameters(m, G)
    state = wm.switch_to_regularizing_chart(
        wm.lift_inertial_state(P.InertialState(y), par, start), par
    )
    switches, left = 0, BUDGET_PROJECT
    while True:

        def edge(s, w):
            X = np.asarray(x_doc(w[:4]) - x_doc(w[4:8]))
            return np.linalg.norm(X) - 0.6 * min(w[:4] @ w[:4], w[4:8] @ w[4:8])

        def done(s, w):
            return w[8] - T

        done.terminal = edge.terminal = True
        edge.direction = -1
        w, ch = state.as_vector(), state.chart
        if edge(0.0, w) < 0:
            raise FlowError(
                f"chart {ch} was selected although its unregularised edge is the shortest (t={w[8]:.6g})"
            )
        s = project_flow(
            wm,
            par,
            ch,
            w,
            1e4,
            budget=left,
            must_stop=True,
            rtol=1e-13,
            atol=1e-15,
            events=[done, edge],
        )
        left -= s.nfev
        state = wm.MultiKSState.from_vector(ch, s.y[:, -1])
        if s.t_events[0].size:
            return wm.project_state(state, par).values, state.physical_time, switches
        state = wm.switch_to_regularizing_chart(state, par)
        switches += 1
        if state.chart == ch or switches > MAX_SWITCHES:
            raise FlowError(
                f"switch requested at t={state.physical_time:.6g}, chart {ch} -> {state.chart}, request {switches}"
            )


def d10_pythagorean():
    """D10: project atlas on Burrau's problem."""
    start = np.array(PYTHAGOREAN, float)
    ye, te, ns = project_atlas(
        start, m := np.array([3.0, 4.0, 5.0]), 1.0, 10.0, "central-3"
    )
    err = scaled(ye, ias15(start, m, 1.0, te))
    record(
        "D10_project_atlas_pythagorean",
        "project atlas, with its own switch and projection functions, follows Newton",
        "Burrau 3-4-5 problem to t=10 vs IAS15",
        f"error {err:.1e}, {ns} switches",
        "error<=1e-6",
        err <= 1e-6,
        nums=(err,),
    )


def d10b_switching():
    """D10b: project atlas on systems that need chart switches."""
    worst, total, failed = 0.0, 0, []
    for n, (m, G, y) in enumerate(ensemble()):
        try:
            ye, te, ns = project_atlas(y, m, G, 10.0, list(CHARTS)[n % 3])
            worst, total = hi(worst, scaled(ye, ias15(y, m, G, te))), total + ns
        except Exception as exc:  # the project's guards, budgets, switch failures
            failed.append(f"system {n}: {exc}")
    record(
        "D10b_project_chart_switching",
        "project mid-flight chart transitions keep the trajectory Newtonian",
        "the 12 systems of C2b to t=10 vs IAS15",
        f"max error {worst:.1e}, {total} mid-flight switches, "
        f"stopped by exceptions: {failed or 'none'}",
        "error<=1e-6, >=5 switches, no exceptions",
        worst <= 1e-6 and total >= 5 and not failed,
        nums=(worst,),
    )


def d11_guards():
    """D11: the project refuses inputs outside its declared domain."""
    P = project()
    tr, InertialState, SystemParameters, rng = (
        P.tr,
        P.InertialState,
        P.SystemParameters,
        P.rng,
    )
    ks, wm = P.ks, P.wm
    m, G, y = random_state(rng)
    par = SystemParameters(m, G)
    st = wm.lift_inertial_state(InertialState(y), par, "central-3")
    v = st.as_vector().copy()
    v[9:13] += 0.1 * ks.fiber_generator(v[:4])
    eps = 1e-6 * np.eye(4)
    tests = {
        "nonzero Xi": lambda: wm.project_state(
            wm.MultiKSState.from_vector("central-3", v), par
        ),
        "triple collision": lambda: wm.vector_field(
            wm.MultiKSState("central-3", eps[0], eps[1], 0, np.ones(4), np.ones(4), 1),
            par,
        ),
        "unregularised edge": lambda: wm.vector_field(
            wm.MultiKSState("central-3", st.q1, st.q1, 0, st.P1, st.P2, 1), par
        ),
        "nonzero total momentum": lambda: wm.lift_inertial_state(
            InertialState(y + np.repeat([0, 0.1], 9)), par, "central-3"
        ),
        "collinear SO(3) chart": lambda: tr.reduce_euclidean(
            InertialState(
                np.concatenate(
                    (np.array([[-1, 0, 0], [0, 0, 0], [2.0, 0, 0]]).ravel(), y[9:])
                )
            ),
            par,
        ),
    }
    refused = []
    for name, fn in tests.items():
        try:
            fn()
        except ValueError:
            refused.append(name)
    record(
        "D11_project_domain_guards",
        "project code rejects states outside its declared domain",
        "five out-of-domain inputs",
        f"refused {len(refused)}/5: {refused}",
        "5/5",
        len(refused) == 5,
        "negative_control",
    )


# ---------------------------------------------------------------------------
# Project functions added after an external review (all post-hoc, own random stream)
# ---------------------------------------------------------------------------
def d8b_canonical():
    """D8b: the project's chart transitions preserve the symplectic form on Xi=0.

    Tangent vectors are central differences of the project's lift, or of its
    transition, along zero-momentum physical displacements.  Such curves stay on
    Xi=0, where the reduced symplectic form is the spinor form dq^dP restricted to
    them.  It must equal the physical form sum m_i dx_i^dv_i computed here.
    (The dt^dpt term is absent because t is constant along these curves.)"""
    P = project()
    wm = P.wm
    rng = np.random.default_rng(778)
    worst, bad, h = 0.0, np.inf, 1e-5
    q, p = [0, 1, 2, 3, 4, 5, 6, 7], [9, 10, 11, 12, 13, 14, 15, 16]
    for _ in range(8):
        m, G, y = random_state(rng)
        par = P.SystemParameters(m, G)
        E = np.array(
            [
                to_com(e[:9].reshape(3, 3), e[9:].reshape(3, 3), m)
                for e in rng.normal(size=(12, 18))
            ]
        )
        mm = np.repeat(m, 3)
        half = (E[:, :9] * mm) @ E[:, 9:].T
        omega = half - half.T
        for c in CHARTS:
            g1, g2 = rng.uniform(-3, 3, 2), rng.uniform(-3, 3, 2)
            lift_c = lambda w: wm.lift_inertial_state(
                P.InertialState(w), par, c, angles=g1
            )
            maps = [lambda w: lift_c(w).as_vector()]
            maps += [
                lambda w, t=t: wm.transition_chart(
                    lift_c(w), par, t, angles=g2
                ).as_vector()
                for t in CHARTS
            ]
            for k, f in enumerate(maps):
                T = np.array([(f(y + h * e) - f(y - h * e)) / (2 * h) for e in E])
                half = T[:, q] @ T[:, p].T
                worst = hi(worst, scaled(half - half.T, omega))
                if k:
                    half = T[:, q] @ (T[:, p] * np.r_[np.full(4, 1.001), np.ones(4)]).T
                    bad = lo(bad, scaled(half - half.T, omega))
    record(
        "D8b_project_transitions_canonical",
        "project lifts and chart transitions preserve the symplectic form on Xi=0",
        "finite differences of the project's own functions along 12 physical directions; 8 states, 3 source x 3 target charts",
        f"max defect {worst:.1e}",
        "<=1e-6 (as for the finite-difference brackets of D1)",
        worst <= 1e-6,
        nums=(worst,),
    )
    record(
        "D8bn_scaled_momentum",
        "transition output with P1 too large by 0.1% must be rejected",
        "same comparison",
        f"min defect {bad:.1e}",
        ">=1e-4",
        bad >= 1e-4,
        "negative_control",
        (bad,),
    )


def shell_inputs(rng):
    """Random arguments for collision_shell_state, with Xi=0 on the edge that does not collide."""
    q2 = rng.normal(size=4)
    q2 *= rng.uniform(0.8, 1.5) / np.linalg.norm(q2)
    P2, f = rng.normal(size=4), np.array([-q2[1], q2[0], -q2[3], q2[2]])
    P2 -= f * (f @ P2) / (f @ f)
    return dict(
        other_q=q2,
        collision_direction=rng.normal(size=4),
        other_momentum=P2,
        energy=float(rng.uniform(-3, 1)),
        physical_time=float(rng.uniform(-1, 1)),
    )


def d12_shell():
    """D12: exact-collision states are the endpoints of Newtonian motion with the requested energy."""
    P = project()
    wm = P.wm
    rng = np.random.default_rng(779)
    eK = eE = eX = eO = 0.0
    bad, rmax, order = np.inf, 0.0, True
    for n in range(60):
        m, G = rng.uniform(0.4, 2.5, 3), float(rng.uniform(0.6, 1.5))
        par, chart, edge = (
            P.SystemParameters(m, G),
            list(CHARTS)[n % 3],
            1 + (n // 3) % 2,
        )
        arg = shell_inputs(rng)
        z = wm.collision_shell_state(par, chart, edge, **arg).as_vector()
        hit, other = (0, 4) if edge == 1 else (4, 0)
        eX = hi(
            eX,
            np.max(np.abs(z[hit : hit + 4])),
            scaled(z[other : other + 4], arg["other_q"]),
            scaled(z[other + 9 : other + 13], arg["other_momentum"]),
            abs(z[8] - arg["physical_time"]),
            abs(z[17] + arg["energy"]),
        )
        d = z[hit + 9 : hit + 13]
        eO = hi(
            eO,
            np.max(
                np.abs(
                    d / np.linalg.norm(d)
                    - arg["collision_direction"]
                    / np.linalg.norm(arg["collision_direction"])
                )
            ),
        )
        eK = hi(
            eK,
            abs(wm.regularized_hamiltonian(wm.MultiKSState.from_vector(chart, z), par)),
        )
        for factor in (1.0, 1.001):  # 1.001: negative control
            start = z.copy()
            start[hit + 9 : hit + 13] *= factor
            rate = np.linalg.norm(
                wm.vector_field(
                    wm.MultiKSState.from_vector(chart, start), par
                ).derivative[hit : hit + 4]
            )
            for sign in (-1, 1):
                w = project_flow(
                    wm, par, chart, start, sign * 0.1 / rate, rtol=1e-13, atol=1e-15
                ).y[:, -1]
                err = abs(energy(inertial_doc(w, chart, m), m, G) - arg["energy"])
                if factor == 1.0:
                    eE = hi(eE, err)
                    rmax = hi(rmax, w[hit : hit + 4] @ w[hit : hit + 4])
                    order = order and sign * (w[8] - z[8]) > 0
                else:
                    bad = lo(bad, err)
    record(
        "D12_project_collision_shell",
        "collision_shell_state gives a collision on K=0 whose emerging motion has the requested energy",
        "60 random cases, 3 charts x 2 edges; project field run both ways to pair distance about 0.01, inertial energy computed here",
        f"K {eK:.1e}, energy {eE:.1e} (r<={rmax:.3f}), arguments kept {eX:.1e}, direction {eO:.1e}, time order {order}",
        "K<=1e-11, energy<=1e-8, arguments and direction<=1e-12, time increasing with s",
        eK <= 1e-11 and eE <= 1e-8 and hi(eX, eO) <= 1e-12 and order,
        nums=(eK, eE, eX, eO, rmax),
    )
    record(
        "D12n_wrong_shell_momentum",
        "collision momentum too large by 0.1% must give the wrong energy",
        "same comparison",
        f"min energy error {bad:.1e}",
        ">=1e-4",
        bad >= 1e-4,
        "negative_control",
        (bad,),
    )


def d13_xi_rates():
    """D13: reported momentum maps and their rates."""
    P = project()
    wm = P.wm
    rng = np.random.default_rng(780)
    e_xi = e_chain = e_zero = 0.0
    least = np.inf
    for n in range(100):
        m, G, y = random_state(rng)
        par, chart = P.SystemParameters(m, G), list(CHARTS)[n % 3]
        z = wm.lift_inertial_state(
            P.InertialState(y), par, chart, angles=rng.uniform(-3, 3, 2)
        ).as_vector()
        if n % 2:  # off Xi=0 and off the energy shell
            z[9:18] += 0.3 * rng.normal(size=9)
        st = wm.MultiKSState.from_vector(chart, z)
        fl = wm.vector_field(st, par)
        d = np.asarray(fl.derivative)
        xi = [xi_doc(z[k : k + 4], z[k + 9 : k + 13]) for k in (0, 4)]
        parts = [
            (
                xi_doc(d[k : k + 4], z[k + 9 : k + 13]),
                xi_doc(z[k : k + 4], d[k + 9 : k + 13]),
            )
            for k in (0, 4)
        ]
        size = max(1.0, np.max(np.abs(d)) * np.max(np.abs(z)))
        e_xi = hi(e_xi, scaled(st.momentum_maps, xi))
        e_chain = hi(
            e_chain,
            np.max(np.abs(fl.momentum_map_derivatives - np.sum(parts, axis=1))) / size,
        )
        e_zero = hi(e_zero, np.max(np.abs(fl.momentum_map_derivatives)) / size)
        least = lo(least, np.max(np.abs(parts)))
    record(
        "D13_project_xi_rates",
        "reported Xi and dXi/ds are correct and Xi is conserved, on and off Xi=0",
        "100 states; own chain rule on the project field, and the exact value zero. A function hard-wired to zero would pass",
        f"Xi {e_xi:.1e}, dXi/ds vs chain rule {e_chain:.1e}, vs zero {e_zero:.1e} (cancelling terms are >={least:.1e})",
        "all<=1e-11 (rates relative to field times state)",
        hi(e_xi, e_chain, e_zero) <= 1e-11,
        nums=(e_xi, e_chain, e_zero, least),
    )


def d14_positions():
    """D14: project_positions away from and at a collision."""
    P = project()
    wm = P.wm
    rng = np.random.default_rng(781)
    away = at = 0.0
    for n in range(60):
        m, G, y = random_state(rng)
        par, chart, edge = (
            P.SystemParameters(m, G),
            list(CHARTS)[n % 3],
            1 + (n // 3) % 2,
        )
        st = wm.lift_inertial_state(
            P.InertialState(y), par, chart, angles=rng.uniform(-3, 3, 2)
        )
        away = hi(away, scaled(wm.project_positions(st, par), y[:9].reshape(3, 3)))
        arg = shell_inputs(rng)
        got = wm.project_positions(
            wm.collision_shell_state(par, chart, edge, **arg), par
        )
        a, b, c = CHARTS[chart]
        x = np.zeros((3, 3))
        x[b if edge == 1 else a] = np.asarray(
            x_doc(arg["other_q"])
        )  # colliding pair at the origin
        at = hi(at, scaled(got, to_com(x, np.zeros((3, 3)), m)[:9].reshape(3, 3)))
    record(
        "D14_project_positions",
        "project_positions returns the barycentric positions, also exactly at a collision",
        "60 random states and 60 exact collision states",
        f"away {away:.1e}, at collision {at:.1e}",
        "both<=1e-12",
        hi(away, at) <= 1e-12,
        nums=(away, at),
    )


def d15_angles():
    """D15: gauge angles are honoured by the lift, the transitions and the circle action."""
    P = project()
    wm = P.wm
    rng = np.random.default_rng(782)
    worst, ignored = 0.0, np.inf
    for n in range(60):
        m, G, y = random_state(rng)
        par, chart = P.SystemParameters(m, G), list(CHARTS)[n % 3]
        ang = rng.uniform(0.3, 2.8, 2) * rng.choice([-1, 1], 2)
        make = lambda g: wm.lift_inertial_state(
            P.InertialState(y), par, chart, angles=g
        )
        st = make(rng.uniform(-3, 3, 2))
        pairs = [(make(ang), make((0.0, 0.0))), (wm.torus_action(st, ang), st)]
        pairs += [
            (
                wm.transition_chart(st, par, t, angles=ang),
                wm.transition_chart(st, par, t),
            )
            for t in CHARTS
        ]
        for turned, plain in pairs:
            turned, plain = turned.as_vector(), plain.as_vector()
            worst = hi(worst, scaled(turned, rot_doc(plain, ang)))
            ignored = lo(
                ignored,
                *(
                    scaled(plain[k : k + 4], rot_doc(plain, ang)[k : k + 4])
                    for k in (0, 4)
                ),
            )
    record(
        "D15_project_gauge_angles",
        "requested gauge angles are applied by lift, torus action and chart transitions",
        "60 states, all target charts; output with angles vs own rotation of the output without angles",
        f"max error {worst:.1e}",
        "<=1e-11",
        worst <= 1e-11,
        nums=(worst,),
    )
    record(
        "D15n_ignored_angles",
        "an implementation that ignores either angle must be detected",
        "same comparison, no rotation",
        f"min error {ignored:.1e}",
        ">=1e-2",
        ignored >= 1e-2,
        "negative_control",
        (ignored,),
    )


def d16_policy():
    """D16: the switch policy, tested directly."""
    P = project()
    wm = P.wm
    rng = np.random.default_rng(783)
    right = moved = 0
    worst = 0.0
    for _ in range(150):
        m, G, y = random_state(rng)
        par, x = P.SystemParameters(m, G), y[:9].reshape(3, 3)
        shortest = min(
            ((0, 1), (1, 2), (0, 2)), key=lambda e: np.linalg.norm(x[e[0]] - x[e[1]])
        )
        covers = lambda c: set(CHARTS[c][:2]) != set(
            shortest
        )  # the a-b edge is the unregularised one
        for c in CHARTS:
            st = wm.lift_inertial_state(P.InertialState(y), par, c, physical_time=0.7)
            chosen, new = wm.choose_regularizing_chart(
                st
            ), wm.switch_to_regularizing_chart(st, par)
            right += (
                covers(chosen)
                and new.chart == chosen
                and (chosen == c or not covers(c))
            )
            moved += new.chart != c
            worst = hi(
                worst,
                scaled(wm.project_state(new, par).values, y),
                abs(new.physical_time - 0.7),
                abs(new.p_t - st.p_t),
            )
    record(
        "D16_project_switch_policy",
        "the project switches exactly when its chart does not regularise the shortest edge, to one that does",
        "150 random states x 3 starting charts; shortest edge found here from the inertial positions",
        f"{right}/450 decisions right, {moved} switches, state/clock/pt error {worst:.1e}",
        "450/450, 150 switches, error<=1e-11",
        right == 450 and moved == 150 and worst <= 1e-11,
        nums=(worst,),
    )


def d17_reported():
    """D17: values the project reports beside its field, on and off the energy shell."""
    P = project()
    wm = P.wm
    rng = np.random.default_rng(785)
    kp = jax.jit(K_pullback)
    edges = {"12": (0, 1), "23": (1, 2), "31": (2, 0)}
    e_k = e_r = e_e = 0.0
    names, swapped = 0, np.inf
    for n in range(150):
        m, G, y = random_state(rng)
        par, chart, x = (
            P.SystemParameters(m, G),
            list(CHARTS)[n % 3],
            y[:9].reshape(3, 3),
        )
        z = wm.lift_inertial_state(
            P.InertialState(y), par, chart, angles=rng.uniform(-3, 3, 2)
        ).as_vector()
        e_e = hi(
            e_e, abs(wm.MultiKSState.from_vector(chart, z).energy - energy(y, m, G))
        )
        r = {k: float(np.linalg.norm(x[i] - x[j])) for k, (i, j) in edges.items()}
        order = [r["12"], r["23"], r["31"]]
        for shift in (0.0, rng.uniform(0.3, 1.3) * rng.choice([-1, 1])):
            z[17] += shift
            st = wm.MultiKSState.from_vector(chart, z)
            fl = wm.vector_field(st, par)
            e_k = hi(
                e_k,
                scaled(fl.hamiltonian, kp(z, m[list(CHARTS[chart])], G)),
                scaled(fl.hamiltonian, np.prod(order) * shift),
            )
        got, named = wm.ordered_pair_distances(st), wm.pair_distances(st)
        e_r = hi(
            e_r,
            scaled(got, order),
            scaled([named[k] for k in edges], order),
            scaled(wm.global_time_rate(st), np.prod(order)),
        )
        swapped = lo(swapped, scaled(np.asarray(got)[[1, 0, 2]], order))
        a, b, c = CHARTS[chart]
        pair = lambda i, j: next(k for k, e in edges.items() if set(e) == {i, j})
        want = (pair(a, c), pair(b, c))
        names += (
            tuple(wm.regularized_channels(chart)) == want
            and tuple(wm.selected_physical_channel(chart, k) for k in (1, 2)) == want
            and set(named) == set(edges)
        )
    record(
        "D17_project_reported_values",
        "reported K, pair distances (each one, in order), energy, clock rate and channel names are right",
        "150 states, on the shell and p_t shifted by 0.3 to 1.3; K vs own inertial pull-back and vs r12 r23 r31 times the shift, "
        "distances and energy from the inertial state",
        f"flow.hamiltonian {e_k:.1e}, distances and clock rate {e_r:.1e}, energy {e_e:.1e}, channel names {names}/150",
        "all<=1e-10, 150/150 names",
        hi(e_k, e_r, e_e) <= 1e-10 and names == 150,
        nums=(e_k, e_r, e_e),
    )
    record(
        "D17n_exchanged_distances",
        "r12 and r23 exchanged must be detected",
        "same comparison",
        f"min error {swapped:.1e}",
        ">=1e-6",
        swapped >= 1e-6,
        "negative_control",
        (swapped,),
    )


def d18_off_shell():
    """D18: transitions carry p_t along instead of recomputing it from the energy."""
    P = project()
    wm = P.wm
    rng = np.random.default_rng(786)
    worst, recomputed, switched = 0.0, np.inf, 0
    for n in range(100):
        m, G, y = random_state(rng)
        par, chart = P.SystemParameters(m, G), list(CHARTS)[n % 3]
        shift = rng.uniform(0.3, 1.3) * rng.choice([-1, 1])
        p_t, time = shift - energy(y, m, G), float(rng.uniform(-1, 1))
        st = wm.lift_inertial_state(
            P.InertialState(y),
            par,
            chart,
            angles=rng.uniform(-3, 3, 2),
            physical_time=time,
            p_t=p_t,
        )
        x = y[:9].reshape(3, 3)
        K = shift * np.prod(
            [np.linalg.norm(x[i] - x[j]) for i, j in ((0, 1), (1, 2), (2, 0))]
        )
        moved = [
            wm.transition_chart(st, par, t, angles=rng.uniform(-3, 3, 2))
            for t in CHARTS
        ]
        moved.append(wm.switch_to_regularizing_chart(st, par))
        switched += moved[-1].chart != chart
        for s in (st, *moved):
            worst = hi(
                worst,
                abs(s.p_t - p_t),
                abs(s.physical_time - time),
                scaled(wm.project_state(s, par).values, y),
                scaled(wm.regularized_hamiltonian(s, par), K),
            )
        recomputed = lo(recomputed, abs(-energy(y, m, G) - p_t))
    record(
        "D18_project_off_shell_transitions",
        "lift and chart changes keep p_t, clock, physical state and K also off the energy shell",
        f"100 states with p_t shifted by 0.3 to 1.3, 3 target charts and the switch function ({switched} real switches)",
        f"max error {worst:.1e}",
        "<=1e-10, at least 10 real switches",
        worst <= 1e-10 and switched >= 10,
        nums=(worst,),
    )
    record(
        "D18n_recomputed_energy",
        "p_t recomputed from the energy must be detected",
        "same comparison",
        f"min error {recomputed:.1e}",
        ">=0.1",
        recomputed >= 0.1,
        "negative_control",
        (recomputed,),
    )


def d19_so3_inverse():
    """D19, D20: way back from the SO(3) quotient, and the body-frame flow."""
    P = project()
    so3 = P.so3
    rng = np.random.default_rng(787)
    leafD = jax.jit(jax.jacfwd(leaf_map))
    back = whole = flow = 0.0
    wrong = np.inf
    for _ in range(60):
        m, G, y = random_state(rng)
        par, w = P.SystemParameters(m, G), jacobi_own(y, m)
        rho, lam, u, v = w.reshape(4, 3)
        e1 = rho / np.linalg.norm(rho)
        e2 = lam - (lam @ e1) * e1
        e2 /= np.linalg.norm(e2)
        body = (w.reshape(4, 3) @ np.column_stack((e1, e2, np.cross(e1, e2)))).ravel()
        q = so3.SO3LeafState(
            par, np.asarray(leaf_map(jnp.array(w)))
        ).to_euclidean_quotient()
        got = np.concatenate((q.rho_body, q.lambda_body, q.p_rho_body, q.p_lambda_body))
        back = hi(back, scaled(got, body))
        flip = got.copy()
        flip[8] *= -1  # third component of p_rho
        wrong = lo(wrong, scaled(flip, body))
        whole = hi(
            whole,
            scaled(
                P.tr.reduce_euclidean(P.InertialState(y), par).reconstruct().values, y
            ),
        )
        g = np.asarray(P.hj(w, m, G))
        fl = P.tf.euclidean_reduced_flow(
            P.tr.TranslationQuotientState(par, *w.reshape(4, 3))
        )
        flow = hi(
            flow,
            scaled(
                so3.leaf_derivative_from_quotient_flow(
                    fl.quotient, fl.quotient_derivative
                ),
                np.asarray(leafD(w)) @ np.concatenate((g[6:], -g[:6])),
            ),
        )
    record(
        "D19_project_so3_inverse",
        "the SO(3) reduction can be undone: body-frame state from the 9 coordinates, inertial state from the reduction",
        "60 states with L!=0; body frame built here from rho and lambda",
        f"body-frame state {back:.1e}, inertial state {whole:.1e}",
        "both<=1e-10",
        hi(back, whole) <= 1e-10,
        nums=(back, whole),
    )
    record(
        "D19n_wrong_sign",
        "opposite sign of the out-of-plane component of p_rho must be detected",
        "same comparison",
        f"min error {wrong:.1e}",
        ">=1e-6",
        wrong >= 1e-6,
        "negative_control",
        (wrong,),
    )
    record(
        "D20_project_body_frame_flow",
        "the project's body-frame flow, in the 9 coordinates, is the reduced Newtonian flow",
        "same 60 states; own autodiff Hamiltonian field pushed through the own quotient map",
        f"max error {flow:.1e}",
        "<=1e-9",
        flow <= 1e-9,
        nums=(flow,),
    )


def observe_xi_tolerance():
    """Not a check: how often the project's absolute |Xi|<=1e-12 rule refuses its own valid states."""
    P = project()
    wm = P.wm

    def refused(st, par):
        try:
            wm.project_state(st, par)
            return 0
        except ValueError:
            return 1

    rng, by_scale = np.random.default_rng(784), {}
    for scale in (1.0, 1e2, 1e3, 1e4):
        n = 0
        for k in range(100):
            m, G, y = random_state(rng)
            y[:9] *= scale
            par = P.SystemParameters(m, G)
            n += refused(
                wm.lift_inertial_state(P.InertialState(y), par, list(CHARTS)[k % 3]),
                par,
            )
        by_scale[f"{scale:g}"] = f"{n}/100"
    by_rtol = {}
    for rtol in (1e-12, 1e-10, 1e-8):
        n = 0
        for m, G, y in ensemble():
            par = P.SystemParameters(m, G)
            st = wm.switch_to_regularizing_chart(
                wm.lift_inertial_state(P.InertialState(y), par, "central-3"), par
            )
            done = lambda s, w: w[8] - 3.0
            done.terminal = True
            w = project_flow(
                wm,
                par,
                st.chart,
                st.as_vector(),
                1e4,
                must_stop=True,
                rtol=rtol,
                atol=rtol * 1e-2,
                events=done,
            ).y[:, -1]
            n += refused(wm.MultiKSState.from_vector(st.chart, w), par)
        by_rtol[f"{rtol:g}"] = f"{n}/12"
    OBSERVATIONS["project_state_refusals_from_absolute_xi_tolerance"] = {
        "meaning": "valid states refused because |Xi| exceeds the project's absolute tolerance 1e-12. The project stops with an "
        "error; it does not return a wrong number.",
        "lift_then_project_by_length_scale": by_scale,
        "after_integration_to_t=3_at_unit_scale_by_rtol": by_rtol,
    }


# ---------------------------------------------------------------------------
# Runner: parts in worker processes, bounded in time, JSON always written
# ---------------------------------------------------------------------------
B1N = [
    f"B1n_{k}"
    for k in (
        "wrong_reduced_mass",
        "missing_cross_term",
        "wrong_sundman_factor",
        "nonzero_xi",
        "off_energy_shell",
    )
]
# part -> [(function name, check ids it must record)], longest part first
PARTS = {
    "generic": [
        ("b1_generic", ["B1_generic_trajectories", *B1N]),
        ("c1_clock", ["C1_one_clock_three_charts"]),
    ],
    "project_atlas": [
        ("d10_pythagorean", ["D10_project_atlas_pythagorean"]),
        ("d10b_switching", ["D10b_project_chart_switching"]),
    ],
    "passage": [
        (
            "b2_passage",
            [
                "B2_passage_all_channels",
                "B3_conservation",
                "B4_collision_law",
                "B5_newton_breaks",
                "B6_limit_of_near_misses",
                "B7_limit_symmetric",
                "B8_near_miss_flow",
                "B6n_pass_through",
            ],
        ),
        ("d9_passage", ["D9_project_collision_passage", "D9b_project_vs_near_misses"]),
    ],
    "project_functions": [
        ("d1_ks", ["D1_project_ks_lift"]),
        ("d2_kepler", ["D2_project_kepler"]),
        ("d3_jacobi", ["D3_project_jacobi"]),
        ("d4_so3", ["D4_project_so3_leaf", "D4n_wrong_body_sign"]),
        ("d5_so3_orbit", ["D5_project_so3_trajectory"]),
        ("d6_pairwise", ["D6_project_pairwise_lift"]),
        (
            "d7_multichart",
            [
                "D7_project_multichart_field",
                "D8_project_transitions",
                "D7n_swapped_masses",
            ],
        ),
        ("d11_guards", ["D11_project_domain_guards"]),
        (
            "d8b_canonical",
            ["D8b_project_transitions_canonical", "D8bn_scaled_momentum"],
        ),
        ("d12_shell", ["D12_project_collision_shell", "D12n_wrong_shell_momentum"]),
        ("d13_xi_rates", ["D13_project_xi_rates"]),
        ("d14_positions", ["D14_project_positions"]),
        ("d15_angles", ["D15_project_gauge_angles", "D15n_ignored_angles"]),
        ("d16_policy", ["D16_project_switch_policy"]),
        ("d17_reported", ["D17_project_reported_values", "D17n_exchanged_distances"]),
        (
            "d18_off_shell",
            ["D18_project_off_shell_transitions", "D18n_recomputed_energy"],
        ),
        (
            "d19_so3_inverse",
            [
                "D19_project_so3_inverse",
                "D19n_wrong_sign",
                "D20_project_body_frame_flow",
            ],
        ),
        ("observe_xi_tolerance", []),
    ],
    "own_atlas": [
        ("c2_pythagorean", ["C2_pythagorean", "C3_pythagorean_outcome"]),
        ("c2b_switching", ["C2b_chart_switching"]),
        (
            "c4_transitions",
            ["C4_transitions", "C5_transitions_canonical", "C5n_nonzero_xi"],
        ),
    ],
    "algebra": [
        (
            "section_a",
            [
                "A1_jacobi_symplectic",
                "A2_jacobi_hamiltonian",
                "A2n_wrong_reduced_mass",
                "A3_central_pairs",
                "A4_ks_position",
                "A5_cotangent_formula",
                "A6_poisson_brackets",
                "A7_gauge_invariance",
                "A4n_wrong_sign",
                "A6n_wrong_momentum_factor",
                "A8_regularised_hamiltonian",
                "A8n_nonzero_xi",
            ],
        )
    ],
}
EXPECTED = sorted(
    (cid for fns in PARTS.values() for _, ids in fns for cid in ids),
    key=lambda c: (c[0], int(re.match(r".(\d+)", c)[1]), c),
)


def failed_check(cid, reason):
    is_control = re.match(r"[A-D]\d+b?n_", cid) or cid == "D11_project_domain_guards"
    return dict(
        id=cid,
        claim_tested="see the function that records this check",
        method="check did not complete",
        observed=clean(f"NOT COMPLETED: {reason}"),
        criterion="the check must complete",
        passed=False,
        kind="negative_control" if is_control else "reference",
        **post_hoc(cid),
        values=[],
    )


def worker(part, repo, conn):
    """Run one part; send each check as soon as it exists."""
    global REPO
    REPO = Path(repo)
    for name, ids in PARTS[part]:
        reason = "the function returned without recording it"
        try:
            if IMPORT_ERROR:
                raise ImportError(f"required package missing: {IMPORT_ERROR}")
            globals()[name]()
        except Exception as exc:  # a crash is a failure, not a skip
            traceback.print_exc()
            reason = f"{type(exc).__name__}: {exc}"
            if not ids:
                OBSERVATIONS[name] = clean(f"not completed: {reason}")
        for cid in ids:
            conn.send(("check", CHECKS.get(cid) or failed_check(cid, reason)))
    conn.send(("observations", OBSERVATIONS))
    conn.send(("done", None))


def run_parts(repo, workers, part_limit, total_limit, results, observations, seconds):
    ctx, start = mp.get_context("spawn"), time.monotonic()
    queue, running = list(PARTS), {}

    def finish(conn, reason):
        part, proc, began = running.pop(conn)
        if proc.is_alive() and reason:
            proc.kill()
        proc.join(10)
        seconds[part] = round(time.monotonic() - began, 1)
        for _, ids in PARTS[part]:
            for cid in ids:
                if cid not in results:
                    store(
                        results,
                        failed_check(
                            cid, reason or f"worker exited with code {proc.exitcode}"
                        ),
                    )
        conn.close()

    try:
        while queue or running:
            now = time.monotonic()
            if now - start > total_limit:
                break
            while queue and len(running) < workers:
                part = queue.pop(0)
                ours, theirs = ctx.Pipe(duplex=False)
                proc = ctx.Process(
                    target=worker, args=(part, str(repo), theirs), daemon=True
                )
                proc.start()
                theirs.close()
                running[ours] = (part, proc, time.monotonic())
            for conn in wait(list(running), timeout=0.5):
                try:
                    tag, data = conn.recv()
                except Exception:  # worker died (EOF) or sent garbage
                    finish(conn, None)
                    continue
                if tag == "check":
                    store(results, data)
                elif tag == "observations":
                    observations.update(data)
                else:
                    finish(conn, None)
            for conn, (part, _, began) in list(running.items()):
                if time.monotonic() - began > part_limit:
                    finish(
                        conn, f"part '{part}' exceeded its limit of {part_limit:g} s"
                    )
    finally:
        for conn in list(running):
            finish(conn, f"run stopped (total limit {total_limit:g} s, or interrupted)")


def store(results, check):
    results[check["id"]] = check
    print(
        f"[{'PASS' if check['passed'] else 'FAIL'}] {check['id']} ({check['kind']}): {check['observed']}  | "
        f"{check['criterion']}",
        flush=True,
    )


def main():
    here = Path(__file__).resolve()
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", type=Path, default=here.parents[3])
    ap.add_argument(
        "--output",
        type=Path,
        default=here.parents[1] / "results" / "independent_wp2.json",
    )
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--part-limit", type=float, default=240.0, help="seconds per part")
    ap.add_argument(
        "--total-limit", type=float, default=480.0, help="seconds for the whole run"
    )
    args = ap.parse_args()
    start, results, observations, seconds, stopped = time.monotonic(), {}, {}, {}, None

    def on_term(*_):
        raise KeyboardInterrupt("terminated")

    signal.signal(signal.SIGTERM, on_term)
    try:
        run_parts(
            args.repo.resolve(),
            max(1, args.workers),
            args.part_limit,
            args.total_limit,
            results,
            observations,
            seconds,
        )
    except BaseException as exc:  # including an interrupt: still write the verdict
        stopped = clean(repr(exc))
        traceback.print_exc()
    checks = [
        results.get(c)
        or failed_check(c, stopped or "part was not started before the total limit")
        for c in EXPECTED
    ]
    passed = sum(c["passed"] for c in checks)
    versions = (
        {}
        if IMPORT_ERROR
        else {m.__name__: m.__version__ for m in (np, scipy, sp, jax, rebound)}
    )
    out = dict(
        work_package="WP2",
        all_passed=passed == len(checks),
        checks_passed=passed,
        checks_total=len(checks),
        reference_checks=sum(c["kind"] == "reference" for c in checks),
        negative_controls=sum(c["kind"] == "negative_control" for c in checks),
        post_hoc_checks=sum(c["post_hoc"] for c in checks),
        post_hoc_added=sum(c["post_hoc_kind"] == "added" for c in checks),
        post_hoc_altered=sum(c["post_hoc_kind"] == "altered" for c in checks),
        stopped_early=stopped,
        checks=checks,
        criteria_changes=CRITERIA_CHANGES,
        limitations=LIMITATIONS,
        observations_not_counted=observations,
        seconds=round(time.monotonic() - start, 1),
        seconds_per_part=seconds,
        workers=args.workers,
        versions=dict(python=sys.version.split()[0], **versions),
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temporary = args.output.with_name(args.output.name + ".tmp")
    temporary.write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")
    temporary.replace(args.output)
    print(f"{passed}/{len(checks)} passed in {out['seconds']} s")
    return 0 if out["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
