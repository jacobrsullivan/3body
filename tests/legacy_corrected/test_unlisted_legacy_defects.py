"""
Defects in frozen legacy code that no quarantined test names clearly.

Three modules are characterised here as they are, wrong results included:

* ``integrators/adaptive_symplectic.py`` returns a state for the wrong time
  and reports success;
* ``geometry/connection_form.py`` returns a zero mechanical connection;
* ``reduction/rotation_reduction.py`` does not align principal axes.

The files are hashed by the WP1Q-v1 lock and are left unchanged. If one of
them is repaired, the tests named ``..._defect`` fail and should be deleted.
The last test shows that no campaign imports the adaptive integrator.

All of this was added on 23 December 2026, after a review had measured the
defects. The limits are post-hoc regression limits, not acceptance criteria.
"""

import ast
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from src.python.coordinates.base import Masses
from src.python.coordinates.cartesian import enforce_barycenter
from src.python.coordinates.shape_space import ShapeSpaceState
from src.python.geometry.connection_form import compute_connection_coefficients
from src.python.integrators.adaptive_symplectic import AdaptiveSymplecticIntegrator
from src.python.integrators.ias15 import IAS15Integrator
from src.python.reduction.rotation_reduction import (
    OrientationConvention,
    RotationReduction,
)

from .test_reduction_identities import random_case
from .test_yoshida_symplectic import (
    MU,
    NEAR_L4,
    PROGRADE,
    SPATIAL,
    difference_jacobian,
    inertial_reference,
    jacobi,
    observed_orders,
    symplectic_defect,
)

ROOT = Path(__file__).resolve().parents[2]
STARTS = pytest.mark.parametrize(
    "start", [PROGRADE, SPATIAL], ids=["prograde", "spatial"]
)
ORDERS = pytest.mark.parametrize("order", [4, 6])


def adaptive_end_state(start, order, tolerance):
    """End state at t = 1, with the success flag checked."""
    integrator = AdaptiveSymplecticIntegrator(
        mu=MU, order=order, error_tolerance=tolerance, ds_init=1e-3, ds_max=1e-3
    )
    result = integrator.integrate(start, 1.0, 1.0)
    assert result.success
    assert result.times[-1] == pytest.approx(1.0, abs=2e-3)
    return result.states_corotating[-1]


def weight_sum(order):
    """Sum of the composition weights. A consistent method has 1."""
    integrator = AdaptiveSymplecticIntegrator(mu=MU, order=order)
    return sum(integrator.coeffs.c) if order == 4 else sum(integrator.coeffs_w)


class TestAdaptiveSymplecticIntegrator:
    @STARTS
    @ORDERS
    def test_wrong_position_with_success_defect(self, start, order):
        """The error is 0.26 to 0.60 at t = 1, whatever the tolerance."""
        reference = inertial_reference(start, 1.0)
        # Control: the integrator used by WP1 agrees with the reference.
        ias15 = IAS15Integrator(mu=MU, tolerance=1e-14).integrate(start, 1.0, 1.0)
        assert np.linalg.norm(ias15.states_corotating[-1] - reference) < 1e-11

        errors = [
            np.linalg.norm(adaptive_end_state(start, order, tol)[:3] - reference[:3])
            for tol in (1e-6, 1e-10)
        ]
        assert min(errors) > 0.2, errors
        # A tolerance 10^4 times tighter changes the error by under 10%.
        assert errors[1] == pytest.approx(errors[0], rel=0.1)

    @STARTS
    @ORDERS
    def test_returned_state_belongs_to_another_time_defect(self, start, order):
        """
        The step advances the state by W ds but the clock by Omega ds, with
        W the weight sum and Omega = r1 + r2. The method therefore converges
        to a point on the true orbit at the time tau, d tau/dt = W/Omega.
        """

        def rate(t, tau):
            x, y, z = inertial_reference(start, tau[0])[:3] if tau[0] > 0 else start[:3]
            omega = np.hypot(np.hypot(x + MU, y), z)
            omega += np.hypot(np.hypot(x - 1 + MU, y), z)
            return [weight_sum(order) / omega]

        tau = solve_ivp(rate, (0, 1), [0.0], rtol=1e-6, atol=1e-8).y[0, -1]
        assert abs(tau - 1.0) > 0.25

        end = adaptive_end_state(start, order, 1e-10)
        at_label = np.linalg.norm(end - inertial_reference(start, 1.0))
        at_tau = np.linalg.norm(end - inertial_reference(start, tau))
        assert at_tau < 0.05 * at_label, (at_tau, at_label)

    def test_order_six_weights_do_not_sum_to_one_defect(self):
        assert weight_sum(4) == pytest.approx(1.0, abs=1e-14)
        # The central weight 1.3151... appears twice.
        assert weight_sum(6) == pytest.approx(2.3151863206839, abs=1e-12)

    @ORDERS
    def test_step_is_first_order_defect(self, order):
        """Measured in the step's own time W ds, so the clock plays no part."""
        integrator = AdaptiveSymplecticIntegrator(mu=MU, order=order)
        reference = inertial_reference(SPATIAL, 0.5 * weight_sum(order))
        errors = []
        for n in (250, 500, 1000):
            state = SPATIAL.copy()
            for _ in range(n):
                state = integrator._symplectic_step(state, 0.5 / n)
            errors.append(np.linalg.norm(state - reference))
        orders = observed_orders(np.array(errors))
        assert np.all(np.abs(orders - 1.0) < 0.2), orders

    @ORDERS
    def test_step_is_not_symplectic_defect(self, order):
        integrator = AdaptiveSymplecticIntegrator(mu=MU, order=order)
        assert integrator.get_info()["type"] == "symplectic"  # what it claims
        step = integrator._symplectic_step
        assert symplectic_defect(difference_jacobian(step, NEAR_L4, 0.05)) > 1e-2

    def test_jacobi_constant_does_not_reveal_the_error(self):
        """Any point of the true orbit has the right Jacobi constant."""
        end = adaptive_end_state(SPATIAL, 4, 1e-10)
        assert abs(jacobi(end)[0] / jacobi(SPATIAL)[0] - 1) < 1e-3
        error = np.linalg.norm(end[:3] - inertial_reference(SPATIAL, 1.0)[:3])
        assert error > 0.5


def triangle(sides):
    """Vertices with body 1 at the origin and body 2 on the x axis."""
    r12, r23, r31 = sides
    x = (r31**2 - r23**2 + r12**2) / (2 * r12)
    return np.array([[0.0, 0.0], [r12, 0.0], [x, np.sqrt(r31**2 - x**2)]])


def direct_connection(sides, m, eps=1e-5):
    """A_i = sum m (q x dq/ds_i) / I in the module's gauge, written out here."""

    def centred(s):
        q = triangle(s)
        return q - m @ q / m.sum()

    q = centred(sides)
    inertia = m @ (q**2).sum(axis=1)
    result = []
    for e in np.eye(3):
        dq = (centred(sides + eps * e) - centred(sides - eps * e)) / (2 * eps)
        result.append(m @ (q[:, 0] * dq[:, 1] - q[:, 1] * dq[:, 0]) / inertia)
    return np.array(result)


@pytest.mark.parametrize("rates", [(0.0, 0.0, 0.0), (0.4, -0.2, 0.7)])
@pytest.mark.parametrize(
    "sides, m",
    [
        ((1.0, 1.0, 1.0), (1.0, 1.0, 1.0)),
        ((1.0, 1.2, 0.9), (1.0, 2.0, 3.0)),
        ((1.3, 0.8, 1.1), (1.0, 2.0, 3.0)),
    ],
)
def test_connection_is_zero_for_static_and_moving_shapes_defect(sides, m, rates):
    """The reconstruction it calls sets all velocities to zero."""
    shape = ShapeSpaceState(
        r12=sides[0],
        r23=sides[1],
        r31=sides[2],
        dr12_dt=rates[0],
        dr23_dt=rates[1],
        dr31_dt=rates[2],
        L=1.0,
    )
    module = compute_connection_coefficients(shape, Masses(*m)).coefficients
    assert np.all(module == 0.0)
    direct = direct_connection(np.array(sides), np.array(m))
    assert np.linalg.norm(direct) > 0.5
    if m == (1.0, 1.0, 1.0):
        np.testing.assert_allclose(direct, [0, 3**-0.5, -(3**-0.5)], atol=1e-9)


@pytest.mark.parametrize("seed", range(10))
def test_principal_axes_are_not_aligned_defect(seed):
    """An aligned state has a diagonal inertia tensor; these do not."""
    state, masses, m = random_case(seed)
    start = enforce_barycenter(state, masses)
    reducer = RotationReduction(OrientationConvention.PRINCIPAL_AXES)

    def residual(q):
        inertia = np.eye(3) * (m @ (q**2).sum(axis=1)) - (m[:, None] * q).T @ q
        off_diagonal = inertia - np.diag(np.diag(inertia))
        return np.abs(off_diagonal).max() / np.abs(inertia).max(), inertia

    module = reducer.reduce(start, masses).state.positions
    assert residual(module)[0] > 1e-3
    # Control: the transposed eigenvector matrix does align the same state.
    axes = np.linalg.eigh(residual(start.positions)[1])[1]
    assert residual(start.positions @ axes)[0] < 1e-13


class ImportClosure:
    """
    Every repository Python file that a set of files can lead to.

    Follows imports at any depth in the file, and also any ``*.py`` name or
    ``src.python...`` module written in a string or a shell script. This is
    wider than what runs. Names assembled at run time are not seen.
    """

    def __init__(self):
        self.by_name = defaultdict(list)
        self.known = {}
        for folder in ("src", "tests", "scripts", "validation-external"):
            for path in (ROOT / folder).rglob("*.py"):
                self.by_name[path.name].append(path)

    def modules(self, name, source):
        """Files for a dotted name, with its parent packages."""
        parts = name.split(".")
        bases = [ROOT, ROOT / "validation-external", *source.parents[:2]]
        found = []
        for base in bases:
            path = base
            for part in parts:
                path = path / part
                found += [path.with_suffix(".py"), path / "__init__.py"]
        found = [path for path in found if path.is_file()]
        return found or self.by_name[f"{parts[-1]}.py"]

    def in_text(self, text, source):
        found = []
        for name in re.findall(r"[\w./-]+\.py\b", text):
            found += self.by_name[Path(name).name]
        for name in re.findall(r"src\.python[\w.]+", text):
            found += self.modules(name.rstrip("."), source)
        return found

    def successors(self, path):
        text = path.read_text(encoding="utf-8", errors="replace")
        if path.suffix != ".py":
            return self.in_text(text, path)
        found = []
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    found += self.modules(alias.name, path)
            elif isinstance(node, ast.ImportFrom):
                prefix = node.module or ""
                if node.level:
                    package = path.parents[node.level - 1]
                    if not package.is_relative_to(ROOT):
                        continue
                    parts = package.relative_to(ROOT).parts
                    prefix = ".".join([*parts, *filter(None, [node.module])])
                for alias in node.names:
                    found += self.modules(f"{prefix}.{alias.name}", path)
            elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                found += self.in_text(node.value, path)
        return found

    def of(self, files):
        seen, stack = set(), list(files)
        while stack:
            path = stack.pop()
            if path not in seen:
                seen.add(path)
                if path not in self.known:
                    self.known[path] = self.successors(path)
                stack += self.known[path]
        return {path.relative_to(ROOT).as_posix() for path in seen}


def test_no_campaign_reaches_the_mislabelled_integrators():
    """Static check of every WP1-WP6 campaign folder and shared script."""
    closure = ImportClosure()
    integrators = "src/python/integrators/"
    bad = {integrators + "adaptive_symplectic.py", integrators + "yoshida8.py"}

    external = ROOT / "validation-external"
    entries = [p for p in external.iterdir() if p.is_dir() or p.suffix == ".py"]
    reached = {}
    for entry in entries:
        files = entry.rglob("*") if entry.is_dir() else [entry]
        files = [p for p in files if p.is_file() and p.suffix in (".py", ".sh")]
        reached[entry.name] = closure.of(files)
    assert {f"wp{k}" for k in range(1, 7)} <= {name[:3] for name in reached}
    assert {name: bad & files for name, files in reached.items() if bad & files} == {}

    # Controls: the search finds imports that are known to exist.
    assert integrators + "ias15.py" in reached["wp1-validation"]
    assert bad <= closure.of(
        [ROOT / "tests/test_integrators.py", ROOT / "tests/test_yoshida8.py"]
    )
