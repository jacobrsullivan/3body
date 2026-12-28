"""
Translation and rotation reduction against the identities they must satisfy.

The quarantined reduction tests start from states with non-zero total momentum
and expect energy and angular momentum to survive the move to the barycentric
frame. They do not: by Koenig's theorem the move removes exactly
|P|^2 / (2M) and R x P. The energy and angular momentum formulas are written
out here, so the comparison does not rest on the module under test.
"""

import numpy as np
import pytest

from src.python.coordinates.base import Masses
from src.python.coordinates.cartesian import CartesianState, enforce_barycenter
from src.python.reduction.rotation_reduction import (
    OrientationConvention,
    RotationReduction,
)
from src.python.reduction.translation_reduction import TranslationReduction

SEEDS = range(10)
CONVENTIONS = [
    OrientationConvention.ALIGN_AXIS_12,
    OrientationConvention.ALIGN_ANGULAR_MOMENTUM,
]
PAIRS = ((0, 1), (1, 2), (2, 0))


def energy(q, v, m):
    kinetic = 0.5 * np.sum(m * np.sum(v**2, axis=1))
    return kinetic - sum(m[i] * m[j] / np.linalg.norm(q[i] - q[j]) for i, j in PAIRS)


def angular_momentum(q, v, m):
    return np.sum(m[:, None] * np.cross(q, v), axis=0)


def distances(q):
    return np.array([np.linalg.norm(q[i] - q[j]) for i, j in PAIRS])


def random_case(seed, planar=False):
    rng = np.random.default_rng(seed)
    q, v = rng.normal(size=(2, 3, 3))
    if planar:
        q[:, 2] = v[:, 2] = 0.0
    m = rng.uniform(0.5, 3.0, 3)
    return CartesianState(q, v, dimension=2 if planar else 3), Masses(*m), m


def random_rotation(seed):
    q, r = np.linalg.qr(np.random.default_rng(1000 + seed).normal(size=(3, 3)))
    q = q * np.sign(np.diag(r))
    return q if np.linalg.det(q) > 0 else -q


@pytest.mark.parametrize("planar", [False, True], ids=["spatial", "planar"])
@pytest.mark.parametrize("seed", SEEDS)
class TestTranslationReduction:
    def test_koenig_decomposition(self, seed, planar):
        """E = E_bary + |P|^2/(2M) and L = L_bary + R x P."""
        state, masses, m = random_case(seed, planar)
        q, v, total = state.positions, state.velocities, m.sum()
        momentum, center = m @ v, m @ q / total
        reduced = TranslationReduction().reduce(state, masses)
        qb, vb = reduced.state.positions, reduced.state.velocities

        com_energy = momentum @ momentum / (2 * total)
        assert com_energy > 1e-3  # the removed part is not negligible
        assert energy(q, v, m) - energy(qb, vb, m) == pytest.approx(
            com_energy, abs=1e-12
        )
        np.testing.assert_allclose(
            angular_momentum(q, v, m) - angular_momentum(qb, vb, m),
            np.cross(center, momentum),
            atol=1e-12,
        )
        np.testing.assert_allclose(m @ qb, 0.0, atol=1e-13)
        np.testing.assert_allclose(m @ vb, 0.0, atol=1e-13)
        np.testing.assert_allclose(distances(qb), distances(q), rtol=1e-13)
        assert reduced.dimension == (9 if planar else 15)
        assert reduced.compute_energy() == pytest.approx(energy(qb, vb, m), abs=1e-12)

    def test_barycentric_states_keep_energy_and_momentum(self, seed, planar):
        """With P = 0 the quarantined expectation is right, and it holds."""
        state, masses, m = random_case(seed, planar)
        start = enforce_barycenter(state, masses)
        reduced = TranslationReduction().reduce(start, masses).state
        before = (start.positions, start.velocities, m)
        after = (reduced.positions, reduced.velocities, m)
        assert energy(*after) == pytest.approx(energy(*before), abs=1e-12)
        np.testing.assert_allclose(
            angular_momentum(*after), angular_momentum(*before), atol=1e-12
        )

    def test_translation_invariance(self, seed, planar):
        """Translating the state leaves the reduced state unchanged."""
        state, masses, _ = random_case(seed, planar)
        shift = np.random.default_rng(500 + seed).normal(size=3)
        if planar:
            shift[2] = 0.0  # an out-of-plane shift is not a planar state
        moved = CartesianState(
            state.positions + shift, state.velocities, dimension=state.dimension
        )
        first = TranslationReduction().reduce(state, masses).state
        second = TranslationReduction().reduce(moved, masses).state
        np.testing.assert_allclose(first.positions, second.positions, atol=1e-13)
        np.testing.assert_allclose(first.velocities, second.velocities, atol=1e-13)


@pytest.mark.parametrize("seed", SEEDS)
class TestRotationReduction:
    @pytest.mark.parametrize("convention", CONVENTIONS, ids=lambda c: c.value)
    def test_scalar_invariants(self, seed, convention):
        """Energy, |L| and all pair distances survive the rotation."""
        state, masses, m = random_case(seed)
        start = enforce_barycenter(state, masses)
        reduced = RotationReduction(convention).reduce(start, masses)
        q, v = reduced.state.positions, reduced.state.velocities
        l0 = angular_momentum(start.positions, start.velocities, m)
        l1 = angular_momentum(q, v, m)
        assert energy(q, v, m) == pytest.approx(
            energy(start.positions, start.velocities, m), abs=1e-12
        )
        assert np.linalg.norm(l1) == pytest.approx(np.linalg.norm(l0), abs=1e-12)
        np.testing.assert_allclose(distances(q), distances(start.positions), rtol=1e-13)
        # The stored label L is the vector *before* the rotation.
        np.testing.assert_allclose(reduced.L, l0, atol=1e-12)

    def test_angular_momentum_gauge_is_canonical(self, seed):
        """L of the reduced state is +|L| z, and body 1-2 has no y component."""
        state, masses, m = random_case(seed)
        start = enforce_barycenter(state, masses)
        reduced = RotationReduction(OrientationConvention.ALIGN_ANGULAR_MOMENTUM)
        out = reduced.reduce(start, masses).state
        l1 = angular_momentum(out.positions, out.velocities, m)
        np.testing.assert_allclose(l1, [0, 0, np.linalg.norm(l1)], atol=1e-12)
        r12 = out.positions[0] - out.positions[1]
        assert abs(r12[1]) < 1e-13 and r12[0] > 0

    def test_angular_momentum_gauge_is_rotation_invariant(self, seed):
        """Rotating the input by any SO(3) element gives the same output."""
        state, masses, _ = random_case(seed)
        start = enforce_barycenter(state, masses)
        turn = random_rotation(seed)
        turned = CartesianState(start.positions @ turn.T, start.velocities @ turn.T)
        reducer = RotationReduction(OrientationConvention.ALIGN_ANGULAR_MOMENTUM)
        first, second = (reducer.reduce(s, masses).state for s in (start, turned))
        np.testing.assert_allclose(first.positions, second.positions, atol=1e-11)
        np.testing.assert_allclose(first.velocities, second.velocities, atol=1e-11)

    def test_planar_axis_gauge(self, seed):
        """ALIGN_AXIS_12 is a full gauge for planar states only."""
        state, masses, m = random_case(seed, planar=True)
        start = enforce_barycenter(state, masses)
        angle = 0.3 + seed
        c, s = np.cos(angle), np.sin(angle)
        turn = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])
        turned = CartesianState(
            start.positions @ turn.T, start.velocities @ turn.T, dimension=2
        )
        reducer = RotationReduction(OrientationConvention.ALIGN_AXIS_12)
        first, second = (reducer.reduce(x, masses).state for x in (start, turned))
        np.testing.assert_allclose(first.positions, second.positions, atol=1e-12)
        np.testing.assert_allclose(first.velocities, second.velocities, atol=1e-12)
        r12 = first.positions[0] - first.positions[1]
        np.testing.assert_allclose(r12, [np.linalg.norm(r12), 0, 0], atol=1e-13)
        # In the plane a z rotation leaves L alone, so the vector is kept too.
        np.testing.assert_allclose(
            angular_momentum(first.positions, first.velocities, m),
            angular_momentum(start.positions, start.velocities, m),
            atol=1e-12,
        )


def test_planar_state_with_out_of_plane_data_is_rejected():
    """The guard that three quarantined 'planar' fixtures trip is correct."""
    with pytest.raises(ValueError, match="Planar motion requires z"):
        CartesianState(np.ones((3, 3)), np.zeros((3, 3)), dimension=2)
