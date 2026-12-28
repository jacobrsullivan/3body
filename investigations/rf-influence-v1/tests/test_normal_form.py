"""Fast tests of rfi.normal_form. Run from the investigation root:

    .env/bin/python -m pytest tests/test_normal_form.py -q

About 30 s on a free machine (most of it compiling the order-3 variational system once).
Published numbers are those quoted in notes/03_kam_normal_form_and_regularity_tests.md
(Kapela and Simo, arXiv:1105.3235v1; Simo 2002), not re-read here.
"""
import json
import math
import pathlib
import sys

import numpy as np
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from rfi import dynamics as dyn, normal_form as nf, stability as stab  # noqa: E402

H_KS = -1.2929708570
UNIT = [1.0, 1.0, 1.0]
EIGHT_Y = (1.99098376991780525, 0.99549188495890265, -0.347901964963101950, 0.695803929926203950)
ROT_Y = (1.9515112915449304, 1.3751748670457718, -0.7065769953712014, 0.8355362677548004)   # M = 0.1484375


def ks_to_reduced(y, M):
    """Kapela-Simo reduced point (section q3 = 0, energy H_KS, angular momentum M) -> (Q1, Q2, P1, P2)."""
    q1, q2, p1, p2 = y
    U = -1.0 / q1 - 1.0 / abs(q2) - 1.0 / abs(q1 - q2)
    a = 1.0 - q2 / q1 + q2 * q2 / q1 ** 2
    b = M / q1 - 2.0 * M * q2 / q1 ** 2
    c = p1 * p1 + p2 * p2 + p1 * p2 + M * M / q1 ** 2 + U - H_KS
    p3 = (-b + math.sqrt(b * b - 4 * a * c)) / (2 * a)
    return np.array([q1, 0.0, q2, 0.0, p1, -(q2 * p3 - M) / q1, p2, p3])


@pytest.fixture(scope="module")
def eight():
    x = ks_to_reduced(EIGHT_Y, 0.0)
    return x, nf.analyse(x, UNIT, 2 * math.pi, 0.0, reduced_input=True, keep_jet=True)


def _roadmap(rid):
    from rfi import catalog
    recs = [r for r in catalog.load("liliao_large", "roadmap_case2") if r["id"] == rid]
    if not recs:
        pytest.skip("catalogue row not available")
    return recs[0]


# ---------------------------------------------------------------- algebra and synthetic maps
def test_compose_matches_direct_evaluation():
    rng = np.random.default_rng(0)
    F = (rng.standard_normal((3, 5)), nf.sym(rng.standard_normal((3, 5, 5))), nf.sym(rng.standard_normal((3, 5, 5, 5))))
    g = (rng.standard_normal((5, 4)), nf.sym(rng.standard_normal((5, 4, 4))), nf.sym(rng.standard_normal((5, 4, 4, 4))))
    h = nf.compose(F, g)
    u = rng.standard_normal(4)
    errs = []
    for eps in (1e-2, 5e-3):
        errs.append(np.abs(nf.poly_eval(F, nf.poly_eval(g, eps * u)) - nf.poly_eval(h, eps * u)).max())
    assert errs[0] < 1e-4 and 10 < errs[0] / errs[1] < 24          # remainder is O(eps^4)


@pytest.mark.parametrize("omega,sigma,tau", [
    ([0.11, 0.37], [1, 1], [[0.7, -0.2], [-0.2, 0.3]]),
    ([0.0084, 0.298], [-1, 1], [[5.9857, 0.5586], [0.5586, -0.0129]]),
    ([0.21, 0.43], [1, -1], [[-1.3, 0.4], [0.4, 0.05]]),
    ([0.13, 0.29], [-1, -1], [[0.0, 1.0], [1.0, 0.0]]),
    ([0.17, 0.31], [1, -1], [[2.0, 1.0], [1.0, 0.5]]),              # degenerate twist
])
def test_synthetic_map_twist_is_recovered(omega, sigma, tau):
    P = nf.synthetic_map_jet(omega, sigma, tau, seed=3)
    assert np.abs(P[1]).max() > 0.05                                 # the conjugacy is not trivial
    r = nf.birkhoff(*P)
    assert np.allclose(r["omega"], omega, atol=1e-13)
    assert r["sigma"] == sigma
    assert np.abs(r["tau"] - np.array(tau)).max() < 1e-10 * max(1.0, np.abs(tau).max())
    assert r["re_d_max"] < 1e-10 and r["tau_asym"] < 1e-10
    assert abs(np.linalg.det(r["tau"]) - np.linalg.det(np.array(tau))) < 1e-9


def test_synthetic_map_is_symplectic_to_order_three():
    P = nf.synthetic_map_jet([0.11, 0.37], [1, -1], [[0.7, -0.2], [-0.2, 0.3]], seed=1)
    D = [P[0], 2 * P[1], 3 * P[2]]
    J0 = [nf.JS_STD, np.zeros((4, 4, 4)), np.zeros((4, 4, 4, 4))]
    S = nf._mp_mul(nf._mp_mul(nf._mp_T(D), J0), D)
    S2 = 0.5 * (S[2] + np.swapaxes(S[2], 2, 3))
    assert np.abs(S[0] - nf.JS_STD).max() < 1e-13 and np.abs(S[1]).max() < 1e-13 and np.abs(S2).max() < 1e-11


def test_henon_closed_form():
    for a1, a2 in ((1.3, 2.1), (0.7, 2.6)):
        r = nf.birkhoff(*nf.henon4_jet(a1, a2))
        assert abs(r["tau"][0, 0] - nf.henon_twist(a1)) < 1e-12
        assert abs(r["tau"][1, 1] - nf.henon_twist(a2)) < 1e-12
        assert abs(r["tau"][0, 1]) < 1e-13


def test_coupled_polynomial_map_against_iteration():
    P = nf.henon4_jet(1.3, 2.3, 0.6, quartic=-0.5)
    r = nf.birkhoff(*P)
    fake = {"_nf": r, "_frame": None, "omega": r["omega"], "sigma": r["sigma"], "tau": r["tau"].tolist()}
    f = nf.frequency_check(fake, (0.004, 0.004), n_iter=2048, iterate=lambda s: nf.poly_eval(P, s))
    assert max(f["rel_diff"]) < 2e-2


def test_birkhoff_rejects_hyperbolic_map():
    P1 = np.diag([2.0, 1.1, 0.5, 1 / 1.1])
    with pytest.raises(ValueError):
        nf.birkhoff(P1, np.zeros((4, 4, 4)), np.zeros((4, 4, 4, 4)))


# ---------------------------------------------------------------- resonance bookkeeping
def test_resonance_list():
    res = nf.resonances([0.008422724708, 0.298092529005], 8)
    assert len(res) == 72 and len([r for r in res if r["order"] <= 4]) == 20
    assert res[0]["k"] == [1, 0] and res[0]["k0"] == 0 and abs(res[0]["dist"] - 0.008422724708) < 1e-15
    assert all(res[i]["dist"] <= res[i + 1]["dist"] for i in range(len(res) - 1))
    d = nf.min_dist_by_order(res, 8)
    assert len(d) == 8 and abs(d[1] - 2 * 0.008422724708) < 1e-14
    exact = nf.resonances([0.125, 0.3], 8)
    assert exact[0]["dist"] < 1e-15 and exact[0]["order"] in (8,)


def test_resonance_action_and_kind():
    om, sig = [0.008422724708, 0.298092529005], [-1, 1]
    tau = np.array([[5.98569301, 0.55864691], [0.55864691, -0.01291422]])
    a, mode = nf.resonance_action([1, 0], 0, om, sig, tau)
    assert mode == 0 and abs(a - om[0] / tau[0, 0]) < 1e-15           # note 03, section 5.3: 0.0014071
    assert abs(a - 0.0014071) < 1e-6
    assert nf.resonance_kind([1, 0], sig) == "single"
    assert nf.resonance_kind([1, 1], sig) == "definite" and nf.resonance_kind([1, -1], sig) == "indefinite"
    assert nf.resonance_kind([1, 1], [1, 1]) == "indefinite"
    assert nf.resonance_action([1, 0], 0, om, [1, 1], np.array([[1.0, 0.0], [0.0, 1.0]]))[0] == math.inf


# ---------------------------------------------------------------- coordinates
def test_reduced_coordinates_agree_with_inertial():
    rng = np.random.default_rng(2)
    m = [0.7, 1.9, 1.2]
    s = rng.standard_normal(12)
    x = nf.to_reduced(s, m)
    back = nf.from_reduced(x, m)
    assert abs(nf.hamiltonian(x, m) - dyn.energy(back, m, 2)) < 1e-12
    assert abs(nf.ang_mom(x) - dyn.angular_momentum(back, m, 2)[2]) < 1e-12
    assert np.allclose(nf.to_reduced(back, m), x, atol=1e-13)
    h0, h1, h2, h3 = nf.hamiltonian_jet(x, m)
    d = 1e-3 * rng.standard_normal(8)
    series = h0 + h1 @ d + d @ h2 @ d + np.einsum("abc,a,b,c->", h3, d, d, d)
    assert abs(series - nf.hamiltonian(x + d, m)) < 1e-8
    assert np.allclose(nf.JC @ h1, nf.vector_field(x, m), atol=1e-12)


# ---------------------------------------------------------------- the figure-eight and a rotating eight
def test_figure_eight_published_values(eight):
    _, r = eight
    assert r["status"] == "ok"
    assert abs(r["omega"][0] - 0.00842272470813) < 1e-12 and abs(r["omega"][1] - 0.29809252900475) < 1e-12
    assert r["sigma"] == [-1, 1]
    d = np.array(r["d_KS"])
    assert -37.610 <= d[0, 0] <= -37.609 and 3.510 <= d[0, 1] <= 3.511 and 0.081 <= d[1, 1] <= 0.082
    assert -15.373 <= r["det_d_KS"] <= -15.372
    assert np.abs(np.array(r["tau"]) - [[5.98569301, 0.55864691], [0.55864691, -0.01291422]]).max() < 2e-8
    assert max(r["sympl_defect_rel"]) < 1e-9 and r["tau_err_rel"] < 1e-8
    assert r["delta4_k"] == [1, 0, 0] and r["tau_inertia"] == [1, 1]
    json.dumps(nf.jsonable(r))


def test_figure_eight_frame_is_symplectic_chart(eight):
    _, r = eight
    jet = r["_jet"]
    assert np.abs(jet["JS"] - nf.JS_STD).max() < 1e-12 and jet["form_is_constant"]


def test_order3_polynomial_approximates_return_map(eight):
    _, r = eight
    jet, fr = r["_jet"], r["_frame"]
    exact = nf.ReducedMap(fr, r["period"], r["relative_rotation"])
    P = (jet["P1"], jet["P2"], jet["P3"])
    d = np.array([0.6, -0.3, 0.5, 0.55])
    errs = [np.abs(exact(e * d) - nf.poly_eval(P, e * d)).max() for e in (2e-3, 1e-3)]
    lin = np.abs(exact(1e-3 * d) - P[0] @ (1e-3 * d)).max()
    assert errs[1] < 1e-8 and errs[1] < 1e-2 * lin and 8 < errs[0] / errs[1] < 32


def test_figure_eight_start_point_invariance(eight):
    x, r = eight
    r2 = nf.analyse(x, UNIT, 2 * math.pi, 0.0, reduced_input=True, start_shift=0.37)
    assert r2["status"] == "ok" and r2["sigma"] == r["sigma"]
    assert np.abs(np.array(r2["tau"]) - np.array(r["tau"])).max() < 1e-7 * np.abs(r["tau"]).max()
    assert abs(r2["det_tau"] - r["det_tau"]) < 1e-7 * abs(r["det_tau"])


def test_thresholds_give_clear_status(eight):
    x, r = eight
    near = nf.apply_thresholds(dict(nf.jsonable(r)), res_tol=0.01)       # omega_1 = 0.0084 < 0.01
    assert near["status"] == "near_resonance" and near["tau"] is None and near["det_tau"] is None
    assert near["unreliable"]["tau"] is not None and "action" not in near["resonances"][0]
    ill = nf.apply_thresholds(dict(nf.jsonable(r)), res_tol=1e-4, err_tol=1e-15)
    assert ill["status"] == "ill_conditioned" and ill["tau"] is None
    assert nf.scores(near)["S2_twist_reach"] is None and nf.scores(near)["S1_resdist"] is not None


def test_scores(eight):
    _, r = eight
    s = nf.scores(r)
    assert abs(s["S0_margin"] - r["margin"]) < 1e-15
    assert abs(s["S1_resdist"] - r["omega"][0]) < 1e-12                  # k = (1, 0), order 1
    unit = r["period"] * abs(r["energy"])
    assert abs(s["S2_twist_reach"] - (r["omega"][0] / r["tau"][0][0]) / unit) < 1e-12
    assert s["S4_combined"] == min(s["S2_twist_reach"], s["S3_nf_radius"]) and 0 < s["S5_twist_cond"] < 1


def test_rotating_eight_relative_periodic_nonzero_angular_momentum():
    x = ks_to_reduced(ROT_Y, 0.1484375)
    T = 6.2189
    th, mis = nf.relative_closure(x, UNIT, T)
    assert mis < 1e-3
    r = nf.analyse(x, UNIT, T, th, reduced_input=True)
    assert r["status"] == "ok" and abs(r["angular_momentum"] - 0.1484375) < 1e-12
    assert abs(r["relative_rotation"]) > 1.0 and r["refine"]["residual_out"] < 1e-12
    d = np.array(r["d_KS"])
    assert -0.550 <= d[0, 0] <= -0.549 and 3.280 <= d[0, 1] <= 3.281 and 1.557 <= d[1, 1] <= 1.558
    assert -11.618 <= r["det_d_KS"] <= -11.617


# ---------------------------------------------------------------- unequal masses (route B proper)
def test_unequal_masses_relabelling_and_linear_part():
    rec = _roadmap("liliao_large:roadmap_case2:2.6000_37.5000")
    s0 = dyn.flatten(rec["q0"], rec["v0"])
    m, T, th = rec["masses"], rec["period"], rec["relative_rotation"]
    r = nf.analyse(s0, m, T, th)
    assert r["status"] == "ok" and max(r["sympl_defect_rel"]) < 1e-8 and r["tau_err_rel"] < 1e-6
    # stability indices of the reduced 4x4 map against the 12x12 monodromy route of rfi.stability
    M12, _ = stab.monodromy(s0, m, T, 2, th)
    rho, _ = stab.stability_indices(M12, 8, 2, th, False)
    assert np.allclose(sorted(np.real(rho)), sorted(r["rho"]), atol=1e-6)
    # relabel the bodies: another body becomes the origin of the heliocentric chart
    s = np.array(r["state0"])
    perm = [2, 0, 1]
    sp = np.concatenate([s[:6].reshape(3, 2)[perm].ravel(), s[6:].reshape(3, 2)[perm].ravel()])
    r2 = nf.analyse(sp, [m[i] for i in perm], r["period"], r["relative_rotation"])
    assert r2["status"] == "ok" and r2["sigma"] == r["sigma"]
    assert np.abs(np.array(r2["tau"]) - np.array(r["tau"])).max() < 1e-6 * np.abs(r["tau"]).max()
    assert abs(r2["det_tau_hat"] - r["det_tau_hat"]) < 1e-6 * abs(r["det_tau_hat"])


def test_unstable_orbit_is_reported_not_elliptic():
    rec = _roadmap("liliao_large:roadmap_case2:0.1000_0.1000")
    r = nf.analyse(dyn.flatten(rec["q0"], rec["v0"]), rec["masses"], rec["period"], rec["relative_rotation"])
    assert r["status"] == "not_elliptic" and r.get("tau") is None and r["margin"] < 0


def test_relative_equilibrium_fails_cleanly():
    # circular Lagrange orbit: X and xi are parallel, there is no 4-dimensional reduced map
    a = 1.0
    q = np.array([[a * math.cos(t), a * math.sin(t)] for t in (0, 2 * math.pi / 3, 4 * math.pi / 3)])
    w = math.sqrt(3.0 / (a * math.sqrt(3)) ** 3)
    v = np.array([[-w * y, w * x] for x, y in q])
    r = nf.analyse(np.concatenate([q.ravel(), v.ravel()]), UNIT, 2 * math.pi / w, 0.0)
    assert r["status"] == "failed" and "dependent" in r["error"]


def test_analyse_multi_cross_checks_starting_points(eight):
    x, r = eight
    m = nf.analyse_multi(x, UNIT, 2 * math.pi, 0.0, reduced_input=True, shifts=(0.0, 0.19, 0.43))
    assert m["status"] == "ok" and m["multi"]["n_ok"] == 3 and m["multi"]["sigma_equal"]
    assert m["multi"]["spread_rel"] < 1e-8 and m["tau_err_rel"] >= m["tau_err_rel_internal"]
    assert abs(m["det_tau"] - r["det_tau"]) < 1e-7 * abs(r["det_tau"])
    json.dumps(nf.jsonable(m))
