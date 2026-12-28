"""
Lagrange equilateral relative equilibrium with the right angular velocity.

The quarantined tests use omega^2 = G M / R^3 with R the *circumradius*. The
correct relation is omega^2 = G M / a^3 with a = sqrt(3) R the *side*, so the
quarantined start turns 3^(3/4) = 2.28 times too fast and is not an
equilibrium. Two of its lookups also use summary keys that do not exist.
"""

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from src.python.coordinates import (
    CartesianState,
    ConservationMonitor,
    Masses,
    cartesian_to_jacobi,
    cartesian_to_shape_distances,
)
from src.python.coordinates.cartesian import cartesian_rhs

MASS_CASES = [(1.0, 1.0, 1.0), (1.0, 2.0, 3.0), (0.2, 1.0, 5.0)]


def lagrange_state(mass_values, radius=1.0, omega_factor=1.0):
    """Equilateral triangle rotating about its center of mass."""
    m = np.array(mass_values)
    side = np.sqrt(3) * radius
    omega = omega_factor * np.sqrt(m.sum() / side**3)
    angles = 2 * np.pi * np.arange(3) / 3
    q = radius * np.column_stack([np.cos(angles), np.sin(angles), np.zeros(3)])
    q -= m @ q / m.sum()
    v = omega * np.column_stack([-q[:, 1], q[:, 0], np.zeros(3)])
    return CartesianState(q, v, dimension=2), Masses(*mass_values), omega


def propagate(state, masses, duration, samples=50):
    solution = solve_ivp(
        lambda t, z: cartesian_rhs(t, z, masses, dimension=2),
        (0, duration),
        state.to_flat(),
        t_eval=np.linspace(0, duration, samples),
        method="DOP853",
        rtol=1e-13,
        atol=1e-14,
    )
    assert solution.success
    return solution.t, [CartesianState.from_flat(z, dimension=2) for z in solution.y.T]


def sides(state, masses):
    shape = cartesian_to_shape_distances(state, masses)
    return np.array([shape.r12, shape.r23, shape.r31])


@pytest.mark.parametrize("mass_values", MASS_CASES)
@pytest.mark.parametrize("radius", [0.5, 1.0, 5.0])
def test_acceleration_is_centripetal(mass_values, radius):
    """The algebraic condition: a_i = -omega^2 r_i for every body."""
    state, masses, omega = lagrange_state(mass_values, radius)
    acceleration = cartesian_rhs(0.0, state.to_flat(), masses, dimension=2)[6:]
    expected = -(omega**2) * state.positions[:, :2].ravel()
    np.testing.assert_allclose(acceleration, expected, atol=1e-14 / radius**2)


@pytest.mark.parametrize("mass_values", MASS_CASES)
def test_rigid_rotation_over_one_period(mass_values):
    """State returns after 2 pi / omega; shape and Jacobi lengths are constant."""
    state, masses, omega = lagrange_state(mass_values)
    _, states = propagate(state, masses, 2 * np.pi / omega)
    np.testing.assert_allclose(states[-1].to_flat(), state.to_flat(), atol=1e-9)

    jacobi0 = cartesian_to_jacobi(state, masses)
    for sample in states:
        np.testing.assert_allclose(sides(sample, masses), np.sqrt(3), rtol=1e-9)
        jacobi = cartesian_to_jacobi(sample, masses)
        for name in ("r1", "r2"):
            assert np.linalg.norm(getattr(jacobi, name)) == pytest.approx(
                np.linalg.norm(getattr(jacobi0, name)), rel=1e-9
            )


def test_conservation_monitor_over_one_period():
    state, masses, omega = lagrange_state((1.0, 1.0, 1.0))
    monitor = ConservationMonitor(state, masses)
    for t, sample in zip(*propagate(state, masses, 2 * np.pi / omega)):
        monitor.record(t, sample, masses)
    summary = monitor.get_summary()
    # The quarantined test asks for "max_rel_error" and "max_error".
    assert summary["energy"]["max"] < 1e-11
    assert summary["angular_momentum"]["max"] < 1e-11
    assert summary["linear_momentum"]["max"] < 1e-11


def test_quarantined_angular_velocity_is_not_an_equilibrium():
    """The old start flies apart: at the old period the side has grown > 5x."""
    state, masses, omega = lagrange_state((1.0, 1.0, 1.0), omega_factor=3**0.75)
    assert omega == pytest.approx(np.sqrt(3.0))  # sqrt(M / R^3), as in the old file
    _, states = propagate(state, masses, 2 * np.pi / omega)
    assert sides(states[-1], masses).min() > 5 * np.sqrt(3)
