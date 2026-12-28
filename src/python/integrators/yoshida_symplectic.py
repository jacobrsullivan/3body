"""
Sixth-order symplectic integrator for the CR3BP (corrected replacement).

``YoshidaSymplecticIntegrator`` is a 7-stage symmetric composition of the
second-order drift-kick-drift map, with Yoshida's (1990) "solution A"
coefficients.  Its order of accuracy is **six**, not eight.  It is symplectic
in the canonical variables

    q = (x, y, z),    p = (vx - y, vy + x, vz),

for the autonomous rotating-frame Hamiltonian

    H(q, p) = |p|^2/2 - (x p_y - y p_x) - (1 - mu)/r1 - mu/r2 = -C/2,

where C is the Jacobi constant.  H is split into two parts, and each part is
advanced by its own *exact* flow:

* drift, H_A = |p|^2/2 - (x p_y - y p_x): uniform straight-line motion in the
  inertial frame seen from the rotating frame.  For a time tau,
  q -> R(-tau)(q + tau p) and p -> R(-tau) p, with R the rotation about z;
* kick, H_B = -(1 - mu)/r1 - mu/r2: p changes by tau times gravity alone, and
  q is fixed.  Gravity depends on position only.

Each stage is therefore an exact Hamiltonian flow, so any composition of the
stages is symplectic, and the symmetric composition with these coefficients
has order six.

Why the older class is wrong
----------------------------
``src/python/integrators/yoshida8.py`` (``Yoshida8Integrator``) uses the same
coefficients but splits differently.  Its drift is ``q += tau v`` in
rotating-frame velocities, and its "kick" adds ``tau`` times the full
rotating-frame acceleration, which contains the Coriolis term
``(2 vy, -2 vx, 0)``.  That acceleration depends on the velocity being
updated, so the kick is an explicit Euler step and not the exact flow of
anything.  The stages are then neither symplectic nor time-symmetric, the
order conditions behind the coefficients do not apply, and the measured order
tends to about one with a Jacobi error that grows without bound.  That file is
hashed by the WP1Q-v1 lock and is left as it was; use this module instead.

Limits
------
* The step is fixed.  There is no regularisation: accuracy is lost in close
  approaches to a primary, and the step has to be chosen for the closest one.
* Bounded Jacobi error is a statement about regular motion at a sufficiently
  small step.  It says nothing about the position (phase) error, which grows
  with time.
* This is a float64 utility.  It is not part of the WP1 qualified chain, which
  uses IAS15.

References:
    Yoshida, H. (1990). Construction of higher order symplectic integrators.
    Physics Letters A, 150(5-7), 262-268.
"""

import math
from typing import Tuple

import numpy as np

from src.python.integrators.base import (
    IntegrationFailedException,
    IntegrationResult,
    IntegratorBase,
)

# Yoshida (1990), sixth order, solution A: w3, w2, w1, w0, w1, w2, w3.
YOSHIDA6_COEFFICIENTS = np.array(
    [
        0.78451361047755726382,
        0.23557321335935813368,
        -1.17767998417887100695,
        1.31518632068391121889,
        -1.17767998417887100695,
        0.23557321335935813368,
        0.78451361047755726382,
    ]
)


def velocity_to_canonical(state: np.ndarray) -> np.ndarray:
    """Map [x, y, z, vx, vy, vz] to canonical [x, y, z, px, py, pz]."""
    x, y, z, vx, vy, vz = state
    return np.array([x, y, z, vx - y, vy + x, vz])


def canonical_to_velocity(state: np.ndarray) -> np.ndarray:
    """Map canonical [x, y, z, px, py, pz] to [x, y, z, vx, vy, vz]."""
    x, y, z, px, py, pz = state
    return np.array([x, y, z, px + y, py - x, pz])


class YoshidaSymplecticIntegrator(IntegratorBase):
    """
    Fixed-step sixth-order symplectic integrator for the CR3BP.

    The constructor, ``integrate``, ``dt`` and ``coefficients`` match
    ``Yoshida8Integrator``.  Two behaviours differ on purpose: outputs are
    equally spaced (``duration / n`` with ``n`` the nearest whole number of
    output intervals), and a non-finite state is reported as a failed
    integration instead of being returned with ``success=True``.

    Attributes:
        mu: CR3BP mass parameter
        dt: Largest step to use; the step is reduced slightly so that a whole
            number of steps fits each output interval
    """

    order = 6
    _is_symplectic = True

    def __init__(self, mu: float, dt: float = 0.001):
        """
        Initialize the integrator.

        Args:
            mu: Mass parameter (m2/(m1+m2))
            dt: Fixed timestep (default 0.001)
        """
        super().__init__(mu)
        if not (math.isfinite(dt) and dt > 0):
            raise ValueError(f"dt must be positive and finite, got {dt}")
        self.dt = float(dt)
        self.coefficients = YOSHIDA6_COEFFICIENTS.copy()

        # Kick weights w_i and the merged drift weights between them.
        w = [float(value) for value in self.coefficients]
        self._kicks = tuple(w)
        self._drifts = (
            w[0] / 2,
            *((a + b) / 2 for a, b in zip(w, w[1:])),
            w[-1] / 2,
        )

    def _drift(self, s: Tuple, tau: float) -> Tuple:
        """Exact flow of H_A for time tau, in canonical variables."""
        x, y, z, px, py, pz = s
        c, sn = math.cos(tau), math.sin(tau)
        qx, qy = x + tau * px, y + tau * py
        return (
            c * qx + sn * qy,
            c * qy - sn * qx,
            z + tau * pz,
            c * px + sn * py,
            c * py - sn * px,
            pz,
        )

    def _kick(self, s: Tuple, tau: float) -> Tuple:
        """Exact flow of H_B (gravity only) for time tau."""
        x, y, z, px, py, pz = s
        mu = self.mu
        dx1, dx2 = x + mu, x - 1.0 + mu
        rho2 = y * y + z * z
        # Powers rather than math.sqrt keep the map usable with complex
        # arguments, so tests can differentiate it by the complex-step method.
        g1 = (1.0 - mu) * (dx1 * dx1 + rho2) ** -1.5
        g2 = mu * (dx2 * dx2 + rho2) ** -1.5
        g = g1 + g2
        return (
            x,
            y,
            z,
            px - tau * (g1 * dx1 + g2 * dx2),
            py - tau * g * y,
            pz - tau * g * z,
        )

    def canonical_step(self, s: Tuple, h: float) -> Tuple:
        """
        Advance a canonical state (x, y, z, px, py, pz) by one step h.

        h may be negative; ``canonical_step(canonical_step(s, h), -h)``
        returns s up to rounding, because the composition is symmetric.
        """
        drifts = self._drifts
        s = self._drift(s, drifts[0] * h)
        for kick, drift in zip(self._kicks, drifts[1:]):
            s = self._kick(s, kick * h)
            s = self._drift(s, drift * h)
        return s

    def step(self, state: np.ndarray, h: float) -> np.ndarray:
        """Advance a velocity-space state [x, y, z, vx, vy, vz] by one step h."""
        s = tuple(velocity_to_canonical(np.asarray(state, dtype=float)).tolist())
        return canonical_to_velocity(np.array(self.canonical_step(s, h)))

    def _integrate_internal(
        self, initial_state: np.ndarray, duration: float, output_interval: float
    ) -> IntegrationResult:
        """
        Integrate with a constant step.

        Args:
            initial_state: Initial state [x, y, z, vx, vy, vz] (co-rotating)
            duration: Total integration time
            output_interval: Requested time between outputs

        Returns:
            IntegrationResult with trajectory data

        Raises:
            IntegrationFailedException: if the state becomes non-finite (the
                base class turns this into a result with ``success=False``)
        """
        from src.python.utils.coordinates import transform_trajectory_to_inertial

        n_output = max(1, round(duration / output_interval))
        spacing = duration / n_output
        # The small offset stops rounding in the quotient from adding a step.
        steps_per_output = max(1, math.ceil(spacing / self.dt - 1e-9))
        n_steps = n_output * steps_per_output
        h = duration / n_steps

        s = tuple(velocity_to_canonical(initial_state).tolist())
        canonical = [s]
        for k in range(n_output):
            try:
                for _ in range(steps_per_output):
                    s = self.canonical_step(s, h)
            except (OverflowError, ZeroDivisionError) as error:
                raise IntegrationFailedException(
                    f"State left the float64 range before t={(k + 1) * spacing:.6g}"
                ) from error
            if not all(map(math.isfinite, s)):
                raise IntegrationFailedException(
                    f"State became non-finite before t={(k + 1) * spacing:.6g}"
                )
            canonical.append(s)

        times = np.linspace(0.0, duration, n_output + 1)
        states_corotating = np.array(
            [canonical_to_velocity(np.array(value)) for value in canonical]
        )

        return IntegrationResult(
            times=times,
            states_corotating=states_corotating,
            states_inertial=transform_trajectory_to_inertial(states_corotating, times),
            success=True,
            message="Integration completed successfully",
            stats={
                "integrator": "Yoshida-6 symplectic (exact rotating drift)",
                "order": self.order,
                "timestep": h,
                "n_steps": n_steps,
                "n_points": len(times),
                "final_time": times[-1],
            },
        )

    def __repr__(self) -> str:
        """String representation."""
        return f"YoshidaSymplecticIntegrator(mu={self.mu:.6f}, dt={self.dt:.6f})"
