"""Linear stability of a periodic orbit from its monodromy matrix (outcome O1).

The monodromy matrix M has `n_trivial` multipliers equal to 1 that are forced by the symmetries
(translations and boosts, rotations and angular momentum, time shift and energy). They sit in
Jordan blocks, so their numerical eigenvalues are accurate only to about the square root of the
arithmetic precision. The non-trivial multipliers come in reciprocal pairs (lambda, 1/lambda).
With rho = lambda + 1/lambda (the "stability index" of a pair), the orbit is linearly stable when
every rho is real with |rho| < 2. The rho are obtained here from traces of powers of M, which are
insensitive to the Jordan blocks.
"""
from __future__ import annotations

import numpy as np

from . import dynamics as dyn


def n_trivial(dim: int, zero_angular_momentum: bool = False) -> int:
    """Number of multipliers forced to 1.
    Plane: 4 (translations, boosts) + 2 (rotation, angular momentum) + 2 (time, energy) = 8.
    Space, L != 0: 6 + 4 + 2 = 12. Space, L = 0: 6 + 6 + 2 = 14."""
    if dim == 2:
        return 8
    return 14 if zero_angular_momentum else 12


def trivial_power_sum(dim: int, zero_angular_momentum: bool, theta: float, k: int) -> float:
    """Sum of lambda^k over the symmetry-forced multipliers.

    For an orbit that closes after a rotation by theta about the z axis, the monodromy matrix is
    R(-theta) dPhi_T. Directions that are scalars under that rotation keep the multiplier 1; those
    that are vectors in the x-y plane (translations and boosts in the plane, and in space the two
    tilts of the angular momentum) get exp(+-i theta).
    Plane:        4 at 1 (rotation, angular momentum, time, energy) + 4 at exp(+-i theta).
    Space, L!=0:  6 at 1 (z translation and boost, rotation about z, |L|, time, energy)
                  + 6 at exp(+-i theta) (x-y translations and boosts, two tilts).
    Space, L=0:   6 at 1 + 8 at exp(+-i theta).
    With theta = 0 these reduce to 8, 12 and 14."""
    c = float(np.cos(k * theta))
    if dim == 2:
        return 4.0 + 4.0 * c
    return 6.0 + (8.0 if zero_angular_momentum else 6.0) * c


def monodromy(state0, masses, period, dim: int, relative_rotation: float = 0.0, tol: float = 1e-18):
    """Monodromy matrix in double precision. For an orbit periodic up to a rotation by
    `relative_rotation`, returns R(-theta) dPhi_T, whose multipliers are those of the relative
    periodic orbit. Also returns the closure error."""
    sT, jac = dyn.flow_and_jacobian(state0, masses, period, dim, tol)
    if relative_rotation:
        rot = dyn.rotation_matrix(-relative_rotation, dim)
        sT, jac = rot @ sT, rot @ jac
    return jac, float(np.max(np.abs(sT - np.asarray(state0, dtype=float))))


def stability_indices_from_power_sums(p, npairs: int):
    """Stability indices rho_j = lambda_j + 1/lambda_j of the non-trivial block from the power
    sums p[k-1] = sum over non-trivial multipliers of lambda^k, k = 1..npairs."""
    if npairs == 2:
        a = p[0]
        b = (a * a - p[1]) / 2.0
        return np.roots([1.0, -a, b - 2.0]), (a, b)
    if npairs == 3:
        e1 = p[0]
        e2 = (e1 * p[0] - p[1]) / 2.0
        e3 = (e2 * p[0] - e1 * p[1] + p[2]) / 3.0
        # lambda^6 - e1 l^5 + e2 l^4 - e3 l^3 + e2 l^2 - e1 l + 1 = l^3 (rho^3 - e1 rho^2 + (e2-3) rho - (e3 - 2 e1))
        return np.roots([1.0, -e1, e2 - 3.0, -(e3 - 2.0 * e1)]), (e1, e2, e3)
    if npairs == 1:
        return np.array([p[0]]), (p[0],)
    raise ValueError("npairs must be 1, 2 or 3")


def stability_indices(M, ntriv: int, dim: int | None = None, theta: float = 0.0, zero_L: bool = False):
    """rho values of the non-trivial block of a monodromy matrix M, via traces of powers.
    Pass dim (and theta, zero_L) for orbits periodic up to a rotation."""
    n = M.shape[0]
    npairs = (n - ntriv) // 2
    p, Mk = [], np.eye(n)
    for k in range(1, npairs + 1):
        Mk = Mk @ M
        triv = ntriv if dim is None else trivial_power_sum(dim, zero_L, theta, k)
        p.append(np.trace(Mk) - triv)
    return stability_indices_from_power_sums(p, npairs)


def classify(rho, margin: float = 1e-6):
    """Verdict from stability indices.
    'stable'   : every rho real (|imag| <= margin) and |rho| < 2 - margin
    'unstable' : some rho has |imag| > margin or |rho| > 2 + margin
    'marginal' : otherwise (needs higher precision).
    Returns (verdict, type string) where the type lists each pair as E (elliptic), H (real
    hyperbolic, rho > 2), I (inverse hyperbolic, rho < -2), C (complex), ? (within margin)."""
    rho = np.asarray(rho, dtype=complex)
    kinds = []
    for r in rho:
        if abs(r.imag) > margin:
            kinds.append("C")
        elif abs(r.real) < 2 - margin:
            kinds.append("E")
        elif r.real > 2 + margin:
            kinds.append("H")
        elif r.real < -2 - margin:
            kinds.append("I")
        else:
            kinds.append("?")
    typ = "".join(sorted(kinds))
    if all(k == "E" for k in kinds):
        return "stable", typ
    if any(k in "CHI" for k in kinds):
        return "unstable", typ
    return "marginal", typ


def spectral_radius(M):
    return float(np.max(np.abs(np.linalg.eigvals(M))))


def symplectic_defect(M, masses, dim: int):
    """max |M^T W M - W| / max|W|, W the symplectic form in (q, v) coordinates: [[0, m],[-m, 0]]."""
    mm = np.repeat(np.asarray(masses, dtype=float), dim)
    n = len(mm)
    W = np.zeros((2 * n, 2 * n))
    W[:n, n:] = np.diag(mm)
    W[n:, :n] = -np.diag(mm)
    return float(np.max(np.abs(M.T @ W @ M - W)) / np.max(np.abs(W)))


def analyse(state0, masses, period, dim: int, relative_rotation: float = 0.0, margin: float = 1e-6):
    """One-call linear stability analysis in double precision. Returns a dict."""
    M, clo = monodromy(state0, masses, period, dim, relative_rotation)
    L = dyn.angular_momentum(state0, masses, dim)
    scale = np.sum(np.abs(np.asarray(masses))) * (1.0 + np.max(np.abs(state0)))
    zero_L = bool(np.linalg.norm(L) < 1e-9 * scale)
    nt = n_trivial(dim, zero_L)
    rho, coeffs = stability_indices(M, nt, dim, relative_rotation, zero_L)
    verdict, typ = classify(rho, margin)
    return {
        "closure": clo, "rho": [[float(r.real), float(r.imag)] for r in np.atleast_1d(rho)],
        "coeffs": [float(np.real(c)) for c in coeffs], "verdict": verdict, "type": typ,
        "spectral_radius": spectral_radius(M), "n_trivial": nt, "zero_L": zero_L,
        "symplectic_defect": symplectic_defect(M, masses, dim),
        "angles_turns": [float(np.arccos(np.clip(r.real / 2, -1, 1)) / (2 * np.pi))
                         for r in np.atleast_1d(rho) if abs(r.imag) < margin and abs(r.real) <= 2],
    }
