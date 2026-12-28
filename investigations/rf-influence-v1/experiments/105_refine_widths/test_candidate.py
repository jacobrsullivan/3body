"""Tests of experiment 105 (DEVELOPMENT, exploratory).  They check the normalisation of the resonant
coefficients, the zone borders, and that the recommended function and the scoring function
reproduce the stored tables (results/105_refine_widths/candidates.csv, scores.json).

Run from the campaign folder:
    .env/bin/python -m pytest -q -p no:cacheprovider experiments/105_refine_widths/test_candidate.py
"""
import json
import math
import pathlib
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import candidate as C  # noqa: E402
import w_lib as W  # noqa: E402


@pytest.fixture(scope="module")
def data():
    df, jets = W.load()
    cand = pd.read_csv(W.OUT / "candidates.csv")
    scores = json.loads((W.OUT / "scores.json").read_text())
    return df, jets, cand, scores


def _synthetic_jet(k, A, sig, omega):
    """Jet in eigen-coordinates of the map z_j -> lam_j (z_j + i sigma_j dg/d conj z_j) with
    g = A m_k + conj(A) conj(m_k); no other term."""
    lam = np.array([np.exp(2j * np.pi * omega[0]), np.exp(-2j * np.pi * omega[0]),
                    np.exp(2j * np.pi * omega[1]), np.exp(-2j * np.pi * omega[1])])
    n = abs(k[0]) + abs(k[1])
    e = W._monomial_exponents(k)
    ec = [e[1], e[0], e[3], e[2]]
    T = np.zeros((4,) * n, dtype=complex)

    def add(comp, expo, coef):
        import itertools
        idx = tuple(i for i in range(4) for _ in range(expo[i]))
        perms = set(itertools.permutations(idx))
        for p in perms:
            T[(comp,) + p] += coef / len(perms)
    for j in range(2):
        for expo, a in ((e, A), (ec, np.conj(A))):          # d/d conj z_j of a * u^expo
            p = expo[2 * j + 1]
            if p:
                ex = list(expo)
                ex[2 * j + 1] -= 1
                add(2 * j, ex, 1j * sig[j] * lam[2 * j] * a * p)
            p = expo[2 * j]                                    # conj component: -i sigma d/d z_j
            if p:
                ex = list(expo)
                ex[2 * j] -= 1
                add(2 * j + 1, ex, -1j * sig[j] * lam[2 * j + 1] * a * p)
    z3, z4 = np.zeros((4, 4, 4), complex), np.zeros((4, 4, 4, 4), complex)
    den3 = lam[None, :, None, None] * lam[None, None, :, None] * lam[None, None, None, :] - lam[:, None, None, None]
    return {"lam": lam, "sigma": np.array(sig), "B": T if n == 3 else z3, "R": T if n == 4 else z4,
            "H2": z3, "den3": den3}


@pytest.mark.parametrize("k", [(1, 2), (2, -1), (3, 0), (0, 3), (2, 2), (1, -3), (4, 0), (3, 1), (2, -2)])
@pytest.mark.parametrize("sig", [(-1, -1), (-1, 1), (1, -1)])
def test_coefficient_normalisation(k, sig):
    A = 0.37 - 1.2j
    jet = _synthetic_jet(k, A, sig, (0.1234, 0.3456))
    out = W.ham_coeffs(jet)[k]
    assert out["A"] == pytest.approx(abs(A), rel=1e-12)
    assert out["spread"] < 1e-12


def test_coefficients_consistent_between_components(data):
    df, jets, cand, scores = data
    cf = pd.read_csv(W.OUT / "coefficients.csv")
    two = cf[cf.n_estimates > 1]
    assert two[two.order == 3].spread.max() < 1e-4
    assert two[two.order == 4].spread.median() < 1e-6
    assert two[two.order == 4].spread.max() < 1e-2


def test_tau_without_nothing_is_stored_tau(data):
    df, jets, cand, scores = data
    for key in list(jets)[::40]:
        assert np.abs(W.tau_without(jets[key], []) - jets[key]["tau"]).max() <= 1e-12 * np.abs(jets[key]["tau"]).max()


def test_zone_borders_order_4_closed_form():
    # order 4: |d - a rho^2| <= W rho^2  ->  rho_in^2 = d / (a + W), rho_out^2 = d / (a - W) (d, a > 0, W < a)
    omega, sigma = (0.2401, 0.3837), (1, 1)
    tau = np.array([[3.0, 0.5], [0.5, 2.0]])
    kap = (1.0, 2.0)
    A = {k: {"A": 0.01} for k in W.KLIST if abs(k[0]) + abs(k[1]) in (3, 4)}
    zs = W.zones(omega, sigma, tau, kap, A)
    z = [q for q in zs if q["k"] == (4, 0)][0]
    d, a, Wd = z["d"], z["a"], z["W"]
    assert d * a > 0 and Wd < abs(a)
    s = math.copysign(1, a)
    assert z["rho_in"] == pytest.approx(math.sqrt(d / (a + s * Wd)), rel=2e-3)
    assert z["rho_out"] == pytest.approx(math.sqrt(d / (a - s * Wd)), rel=2e-3)
    assert z["rho_c"] == pytest.approx(math.sqrt(d / a), rel=1e-12)


def test_scoring_reproduces_known_reference_numbers(data):
    df, jets, cand, scores = data
    sc = W.score(df, df["rho_S2"].to_numpy(), n_boot=0)
    o = sc["sets"]["opened"]
    assert (o["n"], o["n_inside"], o["near_n"]) == (141, 137, 278)       # experiment 101, sections 9 and 10
    assert 10 ** o["med"] == pytest.approx(1.24, abs=0.005)
    assert o["near_acc"] == pytest.approx(0.799, abs=0.0006)
    assert 10 ** sc["sets"]["R4"]["med"] == pytest.approx(1.02, abs=0.006)
    assert sc["sets"]["R3"]["spearman"] == pytest.approx(0.33, abs=0.006)


def test_recommended_function_reproduces_the_table(data):
    df, jets, cand, scores = data
    col = []
    for s in W.SETS_ALL:
        z = np.load(W.OUT / "design" / f"{s}.npz")
        ids = [str(x) for x in z["orbit_id"]]
        for i in range(0, len(ids), 9):
            jet = jets[(s, ids[i])]
            rho = C.rho_cov_from_orbit(jet["omega"], [int(x) for x in jet["sigma"]], jet["tau"], z["c"][i], z["w"][i])
            ref = cand[(cand["set"] == s) & (cand["orbit_id"] == ids[i])]["cov_centre"].iloc[0]
            assert rho == pytest.approx(ref, rel=1e-9)
            col.append(rho)
    assert len(col) >= 45
    # the whole column gives the stored scores
    sc = W.score(df, cand["cov_centre"].to_numpy(float), n_boot=0)
    st = scores["scores"]["cov_centre"]
    for s in W.SCORE_SETS:
        assert sc["sets"][s]["med"] == pytest.approx(st["sets"][s]["med"], abs=1e-12)
        assert sc["sets"][s]["near_acc"] == pytest.approx(st["sets"][s]["near_acc"], abs=1e-12)
    assert sc["transfer"]["med_range"] == pytest.approx(st["transfer"]["med_range"], abs=1e-12)
    assert sc["transfer"]["med_range"] == pytest.approx(0.19, abs=0.006)
    assert sc["transfer"]["pooled_half_w"] == pytest.approx(0.23, abs=0.006)


def test_recommended_equals_frequency_map_quantile_of_experiment_101(data):
    df, jets, cand, scores = data
    q = json.loads((W.ROOT / "results/101_predictor_dev/orbit_quantities.json").read_text())["orbits"]
    fm = {(r["set"], r["id"]): r["fm"]["lam_q50"] for r in q if r.get("fm") and r["fm"].get("lam_q50", 0) > 0}
    n = 0
    for r in cand.itertuples():
        if (r.set, r.orbit_id) in fm:
            assert r.cov_centre == pytest.approx(fm[(r.set, r.orbit_id)] ** -0.5, rel=1e-4)
            n += 1
    assert n == 353


def test_no_test_orbit_and_no_unseal(data):
    import os
    df, jets, cand, scores = data
    assert not os.environ.get("RFI_UNSEAL_LOCKBOX")
    banned = W.test_ids()
    assert len(banned) > 1000 and not any(o in banned for o in df["orbit_id"])
