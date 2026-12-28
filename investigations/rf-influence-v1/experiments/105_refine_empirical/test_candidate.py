"""Tests of experiments/105_refine_empirical/candidate.py.  DEVELOPMENT PHASE.

    .env/bin/python -m pytest experiments/105_refine_empirical/test_candidate.py -q -p no:cacheprovider

The table test needs results/105_refine_empirical/final_table.csv (written by e06_final.py).
"""
import math
import pathlib
import sys

import numpy as np
import pandas as pd
import pytest

HERE = pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import candidate as C  # noqa: E402
import lib105 as L  # noqa: E402


@pytest.fixture(scope="module")
def orbits():
    return L.load_orbits()


def _apply(d, **kw):
    return [C.twist_reach_self((r.omega_1, r.omega_2), (r.sigma_1, r.sigma_2), [[r.tau_11, r.tau_12], [r.tau_21, r.tau_22]],
                               r.U, r.kappa_exact, **kw) for r in d.itertuples()]


def test_reference_mode_is_the_stored_S2(orbits):
    """With the SELF rule switched off the function returns the stored S2, rho_S2 and pair."""
    out = _apply(orbits, self_rule=False)
    assert len(out) == 441
    assert all(o["status"] == "ok" for o in out)
    np.testing.assert_allclose([o["action_hat"] for o in out], orbits.S2, rtol=1e-12)
    np.testing.assert_allclose([o["radius"] for o in out], orbits.rho_S2, rtol=1e-12)
    assert all(o["k"] == (int(a), int(b)) and o["mode"] == int(m) and o["k0"] == int(k0)
               for o, a, b, m, k0 in zip(out, orbits.adm1_k1, orbits.adm1_k2, orbits.adm1_mode, orbits.adm1_k0))


def test_self_rule_on_the_development_orbits(orbits):
    out = _apply(orbits)
    rad = np.array([o["radius"] for o in out])
    assert all(o["status"] == "ok" for o in out)                 # no orbit of the 441 is left undefined
    assert np.all(rad >= orbits.rho_S2.to_numpy() * (1 - 1e-12))  # dropping pairs can only enlarge the radius
    assert all(o["k"][o["mode"] - 1] != 0 for o in out)          # the reported pair obeys the rule
    changed = np.abs(rad / orbits.rho_S2.to_numpy() - 1) > 1e-9
    assert orbits[changed].groupby("set").size().to_dict() == {"R2b": 5, "R3": 26, "R4": 2, "opened": 8, "pilot1": 21, "pilot2": 7}


def test_final_table_is_reproduced(orbits):
    """The rows REF1, E1 and E2 of results/105_refine_empirical/final_table.csv, recomputed from
    candidate.py and the one scoring function."""
    p = L.OUT / "final_table.csv"
    if not p.exists():
        pytest.skip("run e06_final.py first")
    T = pd.read_csv(p)
    rows = {"REF1": np.array([o["radius"] for o in _apply(orbits, self_rule=False)]),
            "E1": np.array([o["radius"] for o in _apply(orbits)]),
            "E2": np.array([C.radius_with_twist_cap((r.omega_1, r.omega_2), (r.sigma_1, r.sigma_2),
                                                    [[r.tau_11, r.tau_12], [r.tau_21, r.tau_22]], r.U, r.kappa_exact)
                            for r in orbits.itertuples()])}
    for tag, pred in rows.items():
        stored = T[T.candidate.str.startswith(tag + " ")].iloc[0]
        sc = L.flat(tag, L.score(orbits, pred, n_boot=0))
        for key, v in sc.items():
            if key == "candidate" or key.endswith((":sp_lo", ":sp_hi")):
                continue
            assert math.isclose(float(stored[key]), float(v), rel_tol=1e-9, abs_tol=1e-9), (tag, key, stored[key], v)
    # headline numbers of the README, E1
    e1 = L.score(orbits, rows["E1"], n_boot=0)
    assert round(e1["R3"]["med"], 2) == 0.11 and round(e1["R3"]["near_acc"], 3) == 0.892
    assert round(e1["opened"]["near_acc"], 3) == 0.799 and round(e1["transfer"]["sd_med"], 3) == 0.131


def test_cross_pair_is_dropped():
    """omega_1 close to a whole number, reached only through the action of mode 2: the stored
    rule uses the pair ((1, 0), mode 2); the SELF rule does not."""
    om, sg = (0.01, 0.30), (-1, -1)
    tau = [[0.0, 1.0], [1.0, -0.001]]       # (tau^T (1,0))_1 = 0, (tau^T (1,0))_2 = 1; d = -0.01, action -0.01: sign of sigma_2
    ref = C.twist_reach_self(om, sg, tau, 1.0, 1.0, self_rule=False)
    new = C.twist_reach_self(om, sg, tau, 1.0, 1.0)
    assert ref["k"] == (1, 0) and ref["mode"] == 2 and math.isclose(ref["action_hat"], 0.01)
    assert new["status"] == "ok" and new["k"][new["mode"] - 1] != 0 and new["action_hat"] > ref["action_hat"]


def test_tie_rule_reports_the_lowest_order():
    """k, 2k, 3k, 4k of one resonance line give the same action; the lowest order is reported."""
    # d_(1,0) = -0.02, so the single-mode action is -0.02 / tau_11: admissible for sigma_1 = -1
    r = C.twist_reach_self((0.02, 0.37), (-1, -1), [[1.0, 0.0], [0.0, 1e-9]], 2.0, 3.0)
    assert r["k"] == (1, 0) and r["mode"] == 1 and r["order"] == 1
    assert math.isclose(r["action_hat"], 0.02 / 1.0 / 2.0)
    assert math.isclose(r["radius"], math.sqrt(r["action_hat"] * 2.0 / (2 * math.pi * 3.0)))


def test_undefined_cases():
    assert C.twist_reach_self((0.1, 0.2), (1, 1), [[0, 0], [0, 0]], 1.0, 1.0)["status"] == "no_admissible_pair"
    assert math.isnan(C.twist_reach_self((0.1, 0.2), (1, 1), [[0, 0], [0, 0]], 1.0, 1.0)["radius"])
    for bad in (dict(omega=(float("nan"), 0.2)), dict(sigma=(0, 1)), dict(U=0.0), dict(kappa_exact=-1.0)):
        kw = dict(omega=(0.1, 0.2), sigma=(1, 1), tau=[[1, 0], [0, 1]], U=1.0, kappa_exact=1.0)
        kw.update(bad)
        assert C.twist_reach_self(**kw)["status"] == "bad_input"
    assert C.predict_regular(1e-3, float("nan")) is None
    assert C.predict_regular(1e-3, 2e-3) == 1 and C.predict_regular(3e-3, 2e-3) == 0
    assert C.predict_regular(1e-3, 2e-3, linearly_stable=False) == 0
    assert math.isnan(C.twist_cap_radius([[0, 0], [0, 0]], 1.0, 0.25))
    assert math.isclose(C.twist_cap_radius([[2.0, 0.5], [0.5, -8.0]], 2.0, 0.5), 0.5 / math.sqrt(2 * math.pi * 2.0 * 8.0))
