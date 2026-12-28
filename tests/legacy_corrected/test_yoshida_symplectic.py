"""
Order, symplecticity and long-run behaviour of the corrected CR3BP integrator.

Replaces the four quarantined cases of tests/test_yoshida8.py. The last class
records that the frozen legacy Yoshida8Integrator lacks these properties.
"""

import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.linalg import expm

from src.python.integrators.ias15 import IAS15Integrator
from src.python.integrators.yoshida8 import Yoshida8Integrator
from src.python.integrators.yoshida_symplectic import (
    YoshidaSymplecticIntegrator,
    canonical_to_velocity,
    velocity_to_canonical,
)

MU = 0.01215
PERIOD = 2 * np.pi
NEAR_L4 = np.array([0.4878, 0.866, 0.0, 0.0, 0.0, 0.0])
PROGRADE = np.array([0.3, 0.0, 0.05, 0.0, 1.6, 0.1])
SPATIAL = np.array([0.4, 0.6, 0.1, 0.1, -0.1, 0.05])
J6 = np.block([[np.zeros((3, 3)), np.eye(3)], [-np.eye(3), np.zeros((3, 3))]])


def jacobi(states):
    """Jacobi constant, written out here so the check is independent."""
    x, y, z, vx, vy, vz = np.atleast_2d(states).T
    r1 = np.sqrt((x + MU) ** 2 + y**2 + z**2)
    r2 = np.sqrt((x - 1 + MU) ** 2 + y**2 + z**2)
    return x**2 + y**2 + 2 * (1 - MU) / r1 + 2 * MU / r2 - vx**2 - vy**2 - vz**2


def inertial_reference(state, duration, mu=MU):
    """
    DOP853 solution of Newton's equations in the inertial frame.

    The primaries move on circles and there is no Coriolis or centrifugal
    term, so this shares neither the equations nor the method under test.
    """

    def rhs(t, s):
        c, sn = np.cos(t), np.sin(t)
        d1 = s[:3] - np.array([-mu * c, -mu * sn, 0.0])
        d2 = s[:3] - np.array([(1 - mu) * c, (1 - mu) * sn, 0.0])
        gravity = (1 - mu) * d1 / np.linalg.norm(d1) ** 3
        gravity += mu * d2 / np.linalg.norm(d2) ** 3
        return np.concatenate([s[3:], -gravity])

    x, y, z, vx, vy, vz = state
    solution = solve_ivp(
        rhs,
        (0, duration),
        [x, y, z, vx - y, vy + x, vz],
        method="DOP853",
        rtol=3e-14,
        atol=1e-15,
    )
    assert solution.success
    c, sn = np.cos(duration), np.sin(duration)
    to_rotating = np.array([[c, sn, 0.0], [-sn, c, 0.0], [0.0, 0.0, 1.0]])
    q = to_rotating @ solution.y[:3, -1]
    p = to_rotating @ solution.y[3:, -1]
    return np.array([*q, p[0] + q[1], p[1] - q[0], p[2]])


def final_errors(cls, state, duration, step_counts, mu=MU):
    """Distance from the reference end state for each number of steps."""
    reference = inertial_reference(state, duration, mu)
    errors = []
    for n in step_counts:
        result = cls(mu=mu, dt=duration / n).integrate(state, duration, duration)
        assert result.stats["n_steps"] == n
        errors.append(np.linalg.norm(result.states_corotating[-1] - reference))
    return np.array(errors)


def observed_orders(errors):
    """log2 error ratios under successive step halving."""
    return np.log2(errors[:-1] / errors[1:])


def difference_jacobian(step, state, h, eps=1e-6):
    """Central-difference Jacobian of one step in canonical variables."""
    s0 = velocity_to_canonical(state)

    def flow(s):
        return velocity_to_canonical(step(canonical_to_velocity(s), h))

    columns = [(flow(s0 + eps * e) - flow(s0 - eps * e)) / (2 * eps) for e in np.eye(6)]
    return np.array(columns).T


def symplectic_defect(m):
    return np.abs(m.T @ J6 @ m - J6).max()


class TestOrderAndStructure:
    @pytest.mark.parametrize(
        "state, duration, step_counts",
        [
            (NEAR_L4, PERIOD, (64, 128, 256)),
            (PROGRADE, 2.0, (64, 128, 256)),
            (SPATIAL, 2.0, (128, 256, 512)),
        ],
        ids=["near-L4", "prograde", "spatial"],
    )
    def test_measured_order_is_six(self, state, duration, step_counts):
        orders = observed_orders(
            final_errors(YoshidaSymplecticIntegrator, state, duration, step_counts)
        )
        assert np.all(np.abs(orders - 6.0) < 0.3), orders

    @pytest.mark.parametrize("mu", [0.001, 0.1, 0.5])
    def test_measured_order_is_six_at_other_mass_ratios(self, mu):
        """Added post hoc: every other test uses mu = 0.01215 only."""
        errors = final_errors(
            YoshidaSymplecticIntegrator, SPATIAL, 2.0, (256, 512, 1024), mu
        )
        orders = observed_orders(errors)
        assert np.all(np.abs(orders - 6.0) < 0.3), orders
        assert errors[-1] < 1e-8

    @pytest.mark.parametrize("state", [NEAR_L4, PROGRADE, SPATIAL])
    def test_flow_map_is_symplectic_at_a_coarse_step(self, state):
        """
        M^T J M = J to rounding for ten steps at h = 0.05.

        The step is coarse on purpose: an accurate but non-symplectic method
        would still show a clear defect. M comes from the complex-step
        derivative, which has no difference-quotient error.
        """
        integrator = YoshidaSymplecticIntegrator(mu=MU, dt=0.05)
        m = np.empty((6, 6))
        for k in range(6):
            s = velocity_to_canonical(state).astype(complex)
            s[k] += 1e-30j
            s = tuple(s.tolist())
            for _ in range(10):
                s = integrator.canonical_step(s, 0.05)
            m[:, k] = np.imag(s) / 1e-30
        assert symplectic_defect(m) < 1e-13 * np.linalg.norm(m, 2) ** 2
        # M must not be trivially close to the identity.
        assert np.linalg.norm(m - np.eye(6)) > 0.1

    def test_step_is_time_reversible(self):
        integrator = YoshidaSymplecticIntegrator(mu=MU, dt=0.05)
        forward = integrator.step(PROGRADE, 0.05)
        assert np.linalg.norm(forward - PROGRADE) > 0.05
        np.testing.assert_allclose(
            integrator.step(forward, -0.05), PROGRADE, atol=1e-13
        )

    def test_drift_is_the_exact_linear_flow(self):
        """Compare the drift with a matrix exponential of Hamilton's equations."""
        generator = np.zeros((6, 6))
        generator[:3, 3:] = np.eye(3)
        for block in (0, 3):
            generator[block, block + 1] = 1.0
            generator[block + 1, block] = -1.0
        s = velocity_to_canonical(SPATIAL)
        drift = YoshidaSymplecticIntegrator(mu=MU)._drift(tuple(s), 0.7)
        np.testing.assert_allclose(drift, expm(0.7 * generator) @ s, atol=1e-14)


class TestLongRun:
    @pytest.mark.parametrize(
        "state, dt, periods, bound",
        [(NEAR_L4, 0.05, 1000, 1e-12), (PROGRADE, 0.02, 200, 2e-8)],
        ids=["near-L4-1000-periods", "prograde-200-periods"],
    )
    def test_jacobi_error_stays_bounded(self, state, dt, periods, bound):
        result = YoshidaSymplecticIntegrator(mu=MU, dt=dt).integrate(
            state, periods * PERIOD, PERIOD / 4
        )
        assert result.success
        constants = jacobi(result.states_corotating)
        error = np.abs(constants / constants[0] - 1)
        quarter = len(error) // 4
        assert error.max() < bound
        # No secular growth: the last quarter is no worse than the first.
        assert error[-quarter:].max() < 1.5 * error[:quarter].max()

    def test_agrees_with_ias15_over_ten_periods(self):
        """The quarantined comparison (dt = 0.01, limit 0.02), far tighter."""
        ours = YoshidaSymplecticIntegrator(mu=MU, dt=0.01)
        ias15 = IAS15Integrator(mu=MU, tolerance=1e-14)
        final = [
            integrator.integrate(NEAR_L4, 10 * PERIOD, PERIOD).states_corotating[-1]
            for integrator in (ours, ias15)
        ]
        assert np.linalg.norm(final[0] - final[1]) < 1e-9


class TestInterface:
    def test_outputs_are_equally_spaced_and_hit_the_end(self):
        result = YoshidaSymplecticIntegrator(mu=MU, dt=0.03).integrate(
            NEAR_L4, 2.0, 0.25
        )
        np.testing.assert_allclose(result.times, np.linspace(0, 2, 9), atol=1e-15)
        assert result.states_corotating.shape == (9, 6)
        assert result.states_inertial.shape == (9, 6)
        assert result.stats["timestep"] <= 0.03
        assert result.stats["order"] == 6

    def test_inertial_output_is_the_rotated_trajectory(self):
        """Added post hoc: only the shape of the inertial output was checked."""
        result = YoshidaSymplecticIntegrator(mu=MU, dt=0.01).integrate(
            SPATIAL, 2.0, 0.25
        )
        expected = []
        for t, state in zip(result.times, result.states_corotating):
            c, sn = np.cos(t), np.sin(t)
            turn = np.array([[c, -sn, 0.0], [sn, c, 0.0], [0.0, 0.0, 1.0]])
            x, y, z, vx, vy, vz = state
            expected.append([*(turn @ [x, y, z]), *(turn @ [vx - y, vy + x, vz])])
        np.testing.assert_allclose(result.states_inertial, expected, atol=1e-14)
        # The two frames must differ clearly, or the check says nothing.
        gap = np.abs(result.states_inertial - result.states_corotating)
        assert gap[1:].max(axis=1).min() > 0.1

    def test_canonical_conversion_round_trip(self):
        there = velocity_to_canonical(SPATIAL)
        np.testing.assert_allclose(canonical_to_velocity(there), SPATIAL, atol=1e-16)

    @pytest.mark.parametrize("dt", [0.0, -0.1, np.nan, np.inf])
    def test_bad_timestep_is_rejected(self, dt):
        with pytest.raises(ValueError):
            YoshidaSymplecticIntegrator(mu=MU, dt=dt)

    def test_non_finite_state_is_reported_as_failure(self):
        """A start so close to a primary that the kick overflows."""
        state = np.array([-MU + 1e-160, 0.0, 0.0, 0.0, 0.0, 0.0])
        result = YoshidaSymplecticIntegrator(mu=MU, dt=1e-200).integrate(
            state, 1e-199, 1e-199
        )
        assert not result.success
        assert "left the float64 range" in result.message

    def test_infinite_state_without_an_exception_is_reported_as_failure(self):
        """
        Added post hoc. The start has p = 0 and lies just inside the float64
        range. Rotating it overflows by addition, which raises no exception,
        so only the check of each output catches it.
        """
        state = np.array([1.7e308, 1.7e308, 0.0, 1.7e308, -1.7e308, 0.0])
        result = YoshidaSymplecticIntegrator(mu=MU, dt=0.2).integrate(state, 0.2, 0.2)
        assert not result.success
        assert "became non-finite" in result.message


class TestLegacyClassLacksTheseProperties:
    """
    Characterisation of the frozen src/python/integrators/yoshida8.py.

    These tests describe a known defect. If the proposed patch is applied,
    they fail, and this class should then be deleted.
    """

    def test_legacy_order_is_far_below_six(self):
        """Below two, and 4096 legacy steps lose to 64 corrected ones."""
        errors = final_errors(Yoshida8Integrator, NEAR_L4, PERIOD, (1024, 2048, 4096))
        orders = observed_orders(errors)
        assert np.all(orders < 2.0), orders
        corrected = final_errors(YoshidaSymplecticIntegrator, NEAR_L4, PERIOD, (64,))
        assert errors[-1] > 10 * corrected[0]

    def test_legacy_step_is_not_symplectic(self):
        """Same difference quotient for both classes, so it discriminates."""
        h = 0.05
        legacy = Yoshida8Integrator(mu=MU, dt=h)._yoshida8_step
        corrected = YoshidaSymplecticIntegrator(mu=MU, dt=h).step
        defect_legacy = symplectic_defect(difference_jacobian(legacy, NEAR_L4, h))
        defect_new = symplectic_defect(difference_jacobian(corrected, NEAR_L4, h))
        assert defect_new < 1e-8
        assert defect_legacy > 1e-3

    def test_legacy_jacobi_error_grows(self):
        """Near L4 at dt = 0.01 the legacy error grows by orders of magnitude."""
        result = Yoshida8Integrator(mu=MU, dt=0.01).integrate(
            NEAR_L4, 10 * PERIOD, PERIOD
        )
        constants = jacobi(result.states_corotating)
        error = np.abs(constants / constants[0] - 1)
        assert error[-1] > 10 * error[1]
        assert error[-1] > 1e-6
