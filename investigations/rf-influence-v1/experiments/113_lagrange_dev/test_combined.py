"""Tests of experiment 113 (DEVELOPMENT PHASE). Run from the campaign folder (about 40 seconds):

    .env/bin/python -B -m pytest experiments/113_lagrange_dev/test_combined.py -q -p no:cacheprovider

Tests that integrate use the stored pilot orbits of experiment 111 or development draws of this
experiment. No test computes anything on a test candidate.
"""
import json
import math
import pathlib
import sys

import pytest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import d_lib as D  # noqa: E402
from d_lib import lf, nb, np  # noqa: E402

sys.path.insert(0, str(D.ROOT / "experiments" / "104_dev_master"))
import combined as CB  # noqa: E402
import d_linear as DL  # noqa: E402
import d_variants as V  # noqa: E402


@pytest.fixture(scope="module")
def p0():
    p = D.all_prep()["lag111-P0"]
    return p, DL.frame(p["orb"], p["twist"]["omega"])


def test_development_draws_do_not_coincide_with_reserved_orbits():
    d = json.loads((D.OUT / "dev_list.json").read_text())
    draws = np.array([[r["beta"], r["q"], r["e"]] for r in d["draws"]])
    assert np.allclose(draws, D.dev_draws(len(draws)), rtol=0, atol=0)          # the list is the seeded block
    tpar, ppar = D.reserved_params()
    for res in (tpar, ppar):
        dist = np.sqrt(((D.m_e_vector(draws)[:, None, :] - D.m_e_vector(res)[None, :, :]) ** 2).sum(axis=2))
        assert dist.min() > 1e-6
    assert d["n_kept_linearly_stable"] >= 44 and d["n_kept_linearly_unstable"] <= 8
    excl = json.loads((D.OUT / "dev_exclusion_list.json").read_text())
    assert len(excl["orbits"]) == len(draws) + 8


def test_guard_refuses_test_candidates():
    with pytest.raises(RuntimeError):
        D.guard_not_reserved("lag111-T000")
    with pytest.raises(RuntimeError):
        D.guard_not_reserved("lag113-X", lf.test_params()[3])
    D.guard_not_reserved("lag113-D000", D.dev_draws(1)[0])


def test_no_result_file_names_a_test_candidate():
    for f in D.OUT.glob("*.json*"):
        assert "lag111-T" not in f.read_text(), f.name


def test_upper_hull_gives_the_exact_maximum():
    rng = np.random.default_rng(5)
    h = np.abs(rng.standard_normal((4000, 2))) * [1.0, 3.0]
    hull = DL.upper_hull(h)
    a = np.abs(rng.standard_normal((200, 2)))
    assert np.allclose(DL.amplitude(hull, a), 2.0 * (a @ h.T).max(axis=1), rtol=1e-12)
    assert len(hull) < 60


def test_mode_projections_equal_those_of_experiment_105(p0):
    import g01_cmodes as g1
    p, fr = p0
    mp_ = g1.mode_projections(p["orb"], p["twist"]["omega"])
    assert np.abs(fr["c"] - mp_["c"]).max() < 1e-12 * np.abs(mp_["c"]).max()
    assert np.allclose(fr["w"], mp_["w"], rtol=0, atol=1e-15)
    assert fr["sigma"] == [int(s) for s in p["twist"]["sigma"]]


def test_shape_amplitude_equals_the_iterated_first_order_motion(p0):
    """A(a) of a seeded neighbour against 3,000 periods of the linearised motion, 64 phases."""
    p, fr = p0
    orb, masses = p["orb"], np.array(p["orb"]["masses"])
    ph, a = DL.neighbour_amplitudes(orb, fr, [(1e-4, 0, 7), (1e-4, 0, 5)], 20261224)
    ng = 64
    Xl, Pl = DL.flow_grid(orb, np.arange(ng) / ng)
    A = np.zeros((ng, 3, 12))
    for i in range(ng):
        S = DL.shape_jac(Xl[i], orb["ell"])
        fld = np.concatenate([Xl[i][6:], nb.accelerations(Xl[i][:6].reshape(3, 2), masses).ravel()])
        cc = S @ fld
        A[i] = (np.eye(3) - np.outer(cc, cc) / (cc @ cc)) @ S @ Pl[i]
    for j, k in enumerate((7, 5)):
        rng = nb._rng(20261224, orb["id"], 0, k)
        phase = float(rng.random())
        xi = rng.standard_normal(16)[:4]
        xi /= np.linalg.norm(xi)
        B = nb.normal_basis(nb.base_point(orb, phase), masses, 2, orb["ell"], orb["u"])
        w = np.linalg.solve(DL.flow_grid(orb, [phase])[1][0], 1e-4 * (B @ xi))
        mx = 0.0
        for _ in range(3000):
            mx = max(mx, np.linalg.norm(A @ w, axis=1).max())
            w = fr["M"] @ w
        amp = DL.amplitude(fr["hull_shape"], a[j:j + 1])[0]
        # the amplitude is the largest value over all phases; it is evaluated on 256 phases and 512
        # directions, so the iterated motion (64 other phases) may exceed it by the grid error only
        assert mx <= amp * 1.005
        assert mx > 0.97 * amp                              # ... and the motion comes close to it


def test_amplitude_matches_the_stored_linear_excursion_of_label_v2(p0):
    p, fr = p0
    rows = [r for r in D.read_jsonl(D.OUT111 / "pilot_neighbours.jsonl") if r["orbit"] == "lag111-P0" and r["rho_index"] == 0]
    ph, a = DL.neighbour_amplitudes(p["orb"], fr, [(r["rho"], r["rho_index"], r["k"]) for r in rows], 20261224)
    assert all(ph[i] == r["phase"] for i, r in enumerate(rows))
    ratio = np.array([r["linear"]["2000"]["excursion"] for r in rows]) / DL.amplitude(fr["hull_shape"], a)
    assert 0.95 < ratio.min() and ratio.max() < 1.3


def test_combined_radius_limits(p0):
    import candidates as C
    p, fr = p0
    tw = p["twist"]
    args = (tw["omega"], [int(s) for s in tw["sigma"]], np.array(tw["tau"]), float(tw["action_unit"]), fr["c"], fr["w"], fr["hull_shape"])
    geo = C.rho_geo(*args[:6], 1, (0, 0))
    assert abs(CB.rho_geo_exc(*args, c_e=math.inf) / geo - 1.0) < 1e-12
    assert abs(CB.rho_geo_exc(*args, c_e=1e9) / geo - 1.0) < 1e-9          # a far limit never binds
    e = CB.E_lin(fr["c"], fr["w"], fr["hull_shape"])
    for c_e in (0.5, 1.0, 2.0):
        ray, orbit = CB.rho_geo_exc(*args, c_e=c_e), CB.rho_combined_orbit(geo, fr["c"], fr["w"], fr["hull_shape"], c_e)
        assert ray <= orbit * (1 + 1e-12) <= min(geo, c_e / e) * (1 + 1e-12)
        assert abs(orbit - min(geo, c_e / e)) < 1e-15
    tiny = 1e-6                                                             # the excursion stops every ray first
    assert abs(CB.rho_geo_exc(*args, c_e=tiny) / (tiny / e) - 1.0) < 1e-9
    assert math.isnan(CB.rho_combined_orbit(math.nan, fr["c"], fr["w"], fr["hull_shape"]))


def test_stored_tables_are_reproduced_by_the_functions():
    import pandas as pd
    ot = pd.read_csv(D.OUT / "dev_orbit_table.csv")
    st = ot[ot.verdict == "stable"]
    for r in list(st.itertuples())[:3] + list(st.itertuples())[-2:]:
        fr = V.load_frame(D.OUT / "linear_frames" / (r.id + ".npz"))
        assert abs(V.variant(fr, V.lines_cap(fr, 4)) / r.rho_geo - 1.0) < 1e-9
        assert abs(CB.E_lin(fr["c"], fr["w"], fr["hull_shape"]) / r.E_lin - 1.0) < 1e-9


def test_scoring_reproduces_the_judges_definition_on_a_small_example():
    import pandas as pd
    import d_score as SC
    orbits = pd.DataFrame({"id": ["a", "b"], "rho50": [1e-3, 1e-2], "code": [0, 0]})
    shares = pd.DataFrame({"id": ["a"] * 4 + ["b"] * 3, "rho": [10 ** -3.5, 1e-3, 10 ** -2.5, 1e-2, 10 ** -2.5, 1e-2, 10 ** -1.5],
                           "share": [1.0, 0.5, 0.0, 0.0, 1.0, 0.4, 0.0]})          # the rung 1e-2 of orbit a is not a near pair
    S = SC.Set(orbits, shares)
    s = S.stats({"a": 1e-3, "b": 1e-3})
    assert s["near_pairs"] == 6
    # a: says yes at 10^-3.5 and 1e-3, no at 10^-2.5 -> all right; b: says no at every rung -> wrong at 10^-2.5 only
    assert s["near_right"] == 5
    assert abs(s["median"] - 0.5) < 1e-12
