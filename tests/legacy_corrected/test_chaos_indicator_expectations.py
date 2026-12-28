"""
MEGNO, FLI and classifier against cases with a known answer.

The quarantined tests expect MEGNO = 2 for the harmonic oscillator. That is
the limit for *linear* growth of the deviation vector. The oscillator is
isochronous, its deviation does not grow, and the right value is 0. They also
label a Duffing case chaotic that settles on a stable period-1 orbit.

Every case but one passes an analytic Jacobian. The default finite-difference
Jacobian is noisy at the 1e-9 level or worse, and the 1e-12 solver tolerance
then forces very small steps; that is what made the old cases slow. The one
exception checks the default over a short time.
"""

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from src.python.validation.chaos_indicators import (
    ChaosAnalyzer,
    FLIIndicator,
    MEGNOIndicator,
    cr3bp_dynamics_wrapper,
)

ALPHA, BETA = -1.0, 1.0
REGULAR_DUFFING = dict(delta=0.1, gamma=0.3, omega=1.0)  # the quarantined case
CHAOTIC_DUFFING = dict(delta=0.3, gamma=0.5, omega=1.2)


def duffing(delta, gamma, omega):
    def rhs(t, s):
        force = gamma * np.cos(omega * t)
        return np.array([s[1], force - delta * s[1] - ALPHA * s[0] - BETA * s[0] ** 3])

    def jacobian(t, s):
        return np.array([[0.0, 1.0], [-ALPHA - 3 * BETA * s[0] ** 2, -delta]])

    return rhs, jacobian


def two_orbit_lyapunov(rhs, period, transient=50, count=250):
    """
    Largest Lyapunov exponent from two neighbouring orbits.

    Uses no Jacobian, no variational equation and no code from the module
    under test.
    """
    gap = 1e-7
    a = np.array([0.1, 0.1])
    b = a + [gap, 0.0]
    total = 0.0
    for k in range(transient + count):
        end = solve_ivp(
            lambda t, s: np.concatenate([rhs(t, s[:2]), rhs(t, s[2:])]),
            (0, period),
            np.concatenate([a, b]),
            method="DOP853",
            rtol=1e-12,
            atol=1e-13,
        ).y[:, -1]
        a, b = end[:2], end[2:]
        distance = np.linalg.norm(b - a)
        if k >= transient:
            total += np.log(distance / gap)
        b = a + (b - a) * gap / distance
    return total / (count * period)


class TestMegnoClosedForms:
    def test_exponential_growth(self):
        """x' = k x gives Y(t) = k t."""
        indicator = MEGNOIndicator(lambda t, s: 0.3 * s, lambda t, s: np.array([[0.3]]))
        times, megno, _ = indicator.compute(
            np.array([1.0]), 20.0, initial_deviation=np.array([1.0])
        )
        np.testing.assert_allclose(megno, 0.3 * times, atol=1e-10)

    def test_linear_growth_tends_to_two(self):
        """Free motion gives Y(t) = 2 (1 - atan(t)/t), which tends to 2."""
        shear = np.array([[0.0, 1.0], [0.0, 0.0]])
        indicator = MEGNOIndicator(lambda t, s: shear @ s, lambda t, s: shear)
        times, megno, _ = indicator.compute(
            np.array([0.0, 1.0]), 500.0, 5.0, initial_deviation=np.array([0.0, 1.0])
        )
        t = times[1:]
        np.testing.assert_allclose(megno[1:], 2 * (1 - np.arctan(t) / t), atol=1e-9)
        assert abs(megno[-1] - 2.0) < 0.01

    def test_harmonic_oscillator_gives_zero(self):
        """The deviation keeps its length, so Y = 0 at all times."""
        rotation = np.array([[0.0, 1.0], [-1.0, 0.0]])
        indicator = MEGNOIndicator(lambda t, s: rotation @ s, lambda t, s: rotation)
        _, megno, norms = indicator.compute(np.array([1.0, 0.0]), 200 * np.pi, 10.0)
        np.testing.assert_allclose(norms, 1.0, atol=1e-10)
        np.testing.assert_allclose(megno, 0.0, atol=1e-10)


def test_megno_tends_to_two_for_a_nonlinear_regular_orbit():
    """A pendulum's period depends on amplitude, so deviations grow linearly."""
    indicator = MEGNOIndicator(
        lambda t, s: np.array([s[1], -np.sin(s[0])]),
        lambda t, s: np.array([[0.0, 1.0], [-np.cos(s[0]), 0.0]]),
    )
    _, megno, _ = indicator.compute(np.array([2.0, 0.0]), 1000.0, 2.0)
    assert abs(megno[len(megno) // 2 :].mean() - 2.0) < 0.05


@pytest.mark.parametrize("indicator", [MEGNOIndicator, FLIIndicator])
def test_default_jacobian_agrees_with_the_analytic_one(indicator):
    """Added post hoc: no other test here uses the finite-difference default."""

    def rhs(t, s):
        return np.array([s[1], -np.sin(s[0])])

    def jacobian(t, s):
        return np.array([[0.0, 1.0], [-np.cos(s[0]), 0.0]])

    results = [
        indicator(rhs, jac).compute(
            np.array([2.0, 0.0]), 5.0, initial_deviation=np.array([1.0, 0.0])
        )
        for jac in (jacobian, None)
    ]
    for analytic, default in zip(*results):
        np.testing.assert_allclose(default, analytic, atol=1e-5)
    assert abs(results[0][1][-1]) > 0.1


class TestDuffing:
    def test_quarantined_case_is_a_stable_periodic_orbit(self):
        rhs, jacobian = duffing(**REGULAR_DUFFING)
        period = 2 * np.pi
        solution = solve_ivp(
            rhs,
            (0, 100 * period),
            [0.1, 0.1],
            method="DOP853",
            rtol=1e-12,
            atol=1e-13,
            t_eval=period * np.arange(95, 101),
        )
        strobe = solution.y
        np.testing.assert_allclose(strobe[:, 1:], strobe[:, :-1], atol=1e-9)

        # Damping fixes the sum of the exponents at -delta, so -delta/2 is the
        # value for a pair of complex Floquet multipliers.
        exponent = two_orbit_lyapunov(rhs, period, count=150)
        assert exponent == pytest.approx(-REGULAR_DUFFING["delta"] / 2, abs=2e-3)

        result = ChaosAnalyzer(rhs, jacobian).analyze(np.array([0.1, 0.1]), 500.0, 10.0)
        assert result.classification == "regular"

    def test_chaotic_case_is_recognised(self):
        rhs, jacobian = duffing(**CHAOTIC_DUFFING)
        exponent = two_orbit_lyapunov(rhs, 2 * np.pi / CHAOTIC_DUFFING["omega"])
        assert exponent > 0.05
        result = ChaosAnalyzer(rhs, jacobian).analyze(np.array([0.1, 0.1]), 300.0, 5.0)
        assert result.classification == "chaotic"
        assert result.metadata["megno_chaotic"] and result.metadata["fli_chaotic"]


def test_cr3bp_escape_finishes_with_an_analytic_jacobian():
    """
    The quarantined escape case, skipped because it ran for over 11 minutes.

    The particle leaves the system and the deviation then grows linearly, so
    the case is regular and MEGNO is close to 2.
    """
    mu = 0.01215

    def jacobian(t, s):
        d1 = s[:3] - np.array([-mu, 0.0, 0.0])
        d2 = s[:3] - np.array([1 - mu, 0.0, 0.0])
        r1, r2 = np.linalg.norm(d1), np.linalg.norm(d2)
        identity = np.eye(3)
        gradient = np.diag([1.0, 1.0, 0.0])
        gradient -= (1 - mu) * (identity / r1**3 - 3 * np.outer(d1, d1) / r1**5)
        gradient -= mu * (identity / r2**3 - 3 * np.outer(d2, d2) / r2**5)
        coriolis = np.array([[0.0, 2.0, 0.0], [-2.0, 0.0, 0.0], [0.0, 0.0, 0.0]])
        return np.block([[np.zeros((3, 3)), identity], [gradient, coriolis]])

    dynamics = cr3bp_dynamics_wrapper(mu)
    start = np.array([0.5, 0.0, 0.0, 0.0, 2.0, 0.0])
    # The hand-written Jacobian must match the module's vector field.
    numeric = np.array(
        [
            (dynamics(0.0, start + 1e-6 * e) - dynamics(0.0, start - 1e-6 * e)) / 2e-6
            for e in np.eye(6)
        ]
    ).T
    np.testing.assert_allclose(jacobian(0.0, start), numeric, atol=1e-7)

    result = ChaosAnalyzer(dynamics, jacobian).analyze(start, 50.0, 2.0)
    assert result.classification == "regular"
    assert abs(result.mean_megno - 2.0) < 0.1
