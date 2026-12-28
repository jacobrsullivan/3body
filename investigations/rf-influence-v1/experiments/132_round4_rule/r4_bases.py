"""Round 4, rule library: three bases of the reduced normal space, for tests only.

Not part of the definition. The registered radius names no basis: every direction is the
projection of a text-fixed 12-vector (RULE_TEXT_ROUND4.md, step R4-6). These three functions each
give, at every phase, an orthonormal basis of the reduced normal space in the coordinates
y = W d. `r4_rule.rays(..., basis=...)` writes the same projection in such a basis, so that a test
can measure that the radius does not depend on the basis. Copied from the library of the scout
"rule" (experiments/130_round4_design/rule/rule4.py, functions basis_frozen, basis_qr,
basis_fixed), with the arithmetic unchanged.

    frozen_svd       the basis of round 3: rfi.neighbourhood.normal_basis (the last four right
                     singular vectors of the conditions; rounding decides which basis comes back)
    qr_complete      the last four columns of the complete QR factor of A^T
    fixed_projected  a fixed 12 x 4 matrix projected onto the space and made orthonormal; this
                     basis changes smoothly along the orbit, unlike the two others
"""
from __future__ import annotations

import numpy as np

import r4_rule as R

_FIXED = {}


def basis_frozen(pd):
    from rfi import neighbourhood as nb
    sg = R.metric_sqrt(pd["masses"], pd["ell"], pd["u"])
    out = np.empty((len(pd["X"]), 12, 4))
    for g, x in enumerate(pd["X"]):
        B = nb.normal_basis(x, pd["masses"], 2, pd["ell"], pd["u"])
        if B.shape[1] != 4:
            raise RuntimeError("normal space of dimension %d at phase %d" % (B.shape[1], g))
        out[g] = B * sg[:, None]
    return out


def basis_qr(pd):
    A = R.condition_rows(pd["X"], pd["masses"], pd["ell"], pd["u"])
    Q, _ = np.linalg.qr(A.transpose(0, 2, 1), mode="complete")
    return Q[:, :, 8:].copy()


def basis_fixed(pd, seed=(130, 7)):
    key = tuple(seed)
    if key not in _FIXED:
        _FIXED[key] = np.random.default_rng(list(seed)).standard_normal((12, 4))
    A = R.condition_rows(pd["X"], pd["masses"], pd["ell"], pd["u"])
    Q, _ = np.linalg.qr(A.transpose(0, 2, 1))
    F = _FIXED[key][None, :, :]
    P = F - Q @ (Q.transpose(0, 2, 1) @ F)
    B, _ = np.linalg.qr(P)
    return B


BASES = {"frozen_svd": basis_frozen, "qr_complete": basis_qr, "fixed_projected": basis_fixed}


def predict_in_basis(orb, twist, K, m, name, n_dir=R.N_DIR, seed=R.SEED, second_seed=None):
    """`r4_rule.predict` with the directions written in the basis `name`. The basis needs the
    states at the phases, so the period is integrated once more here."""
    pd = R.phase_data(orb, [float(x) for x in twist["omega"]])
    return R.predict(orb, twist, K, m, n_dir=n_dir, seed=seed, second_seed=second_seed, basis=BASES[name](pd))
