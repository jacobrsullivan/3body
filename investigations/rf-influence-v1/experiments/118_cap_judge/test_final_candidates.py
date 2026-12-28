"""Tests of experiment 118 (DEVELOPMENT PHASE; nothing here is frozen). Run from the campaign folder:
    .env/bin/python -B -m pytest experiments/118_cap_judge/test_final_candidates.py -q -p no:cacheprovider
Tests 1 to 12 need numpy only (test 11 also rfi.normal_form and rfi.neighbourhood for a comparison
with code of the freeze of 24 December on synthetic input). Tests 13 to 17 read stored development files; tests 15
and 16 integrate one period of development orbits (never a reserved test orbit, never an orbit of
the blind family hpro114). Test 17 needs results/118_cap_judge/rule.json (step 4).

Stated tolerance of the reproduction of the development scores (test 13): the counts of near pairs
and of near pairs right, and the number of orbits on which a cap binds, are reproduced exactly;
median x and the half width to 5e-4.
"""
import json
import math
import pathlib
import sys

import numpy as np
import pytest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True

import final_candidates as FC  # noqa: E402
import j_data as D  # noqa: E402
import j_lib as J  # noqa: E402

#: (near pairs right, near pairs, median x, half width, orbits on which a cap binds) per set and
#: radius, as in results/118_cap_judge/table.md (c_N = 5.12, C_E = 1.41)
EXPECTED = {
    'opened': {'rho_geo': (235, 278, -0.0202, 0.1871, 0), 'PE': (235, 278, -0.0202, 0.1871, 0), 'PN': (235, 278, -0.0202, 0.1871, 4), 'PEN': (235, 278, -0.0202, 0.1871, 4), 'rho_S2': (222, 278, 0.0943, 0.2293, 0), 'rho_cov_c': (229, 278, -0.0003, 0.2098, 0), 'C0': (182, 278, -0.6113, 0.6810, 0)},
    'R4': {'rho_geo': (79, 96, -0.1080, 0.1265, 0), 'PE': (79, 96, -0.1080, 0.1265, 0), 'PN': (79, 96, -0.1080, 0.1265, 0), 'PEN': (79, 96, -0.1080, 0.1265, 0), 'rho_S2': (85, 96, 0.0092, 0.1592, 0), 'rho_cov_c': (85, 96, -0.0520, 0.1294, 0), 'C0': (70, 96, 0.1643, 0.3776, 0)},
    'pilot2': {'rho_geo': (50, 61, -0.0967, 0.2098, 0), 'PE': (50, 61, -0.0967, 0.2098, 0), 'PN': (50, 61, -0.0967, 0.2098, 0), 'PEN': (50, 61, -0.0967, 0.2098, 0), 'rho_S2': (47, 61, -0.0068, 0.3314, 0), 'rho_cov_c': (48, 61, -0.0577, 0.2779, 0), 'C0': (40, 61, -0.4841, 0.5351, 0)},
    'R3': {'rho_geo': (115, 130, -0.0122, 0.1217, 0), 'PE': (115, 130, -0.0122, 0.1217, 0), 'PN': (115, 130, -0.0122, 0.1217, 0), 'PEN': (115, 130, -0.0122, 0.1217, 0), 'rho_S2': (96, 130, 0.2750, 0.1984, 0), 'rho_cov_c': (104, 130, 0.1222, 0.1163, 0), 'C0': (114, 130, 0.0000, 0.1429, 0)},
    'R2b': {'rho_geo': (56, 74, 0.0220, 0.3132, 0), 'PE': (56, 74, 0.0220, 0.3132, 0), 'PN': (56, 74, 0.0220, 0.3132, 0), 'PEN': (56, 74, 0.0220, 0.3132, 0), 'rho_S2': (49, 74, 0.3211, 0.4190, 0), 'rho_cov_c': (53, 74, 0.1358, 0.3286, 0), 'C0': (45, 74, -0.4337, 0.6442, 0)},
    'lagrange_scoring': {'rho_geo': (67, 96, -0.3119, 0.2270, 0), 'PE': (77, 96, -0.0449, 0.2274, 16), 'PN': (73, 96, 0.0206, 0.2866, 17), 'PEN': (73, 96, 0.1008, 0.3129, 21), 'rho_S2': (74, 96, -0.1185, 0.3291, 0), 'rho_cov_c': (73, 96, -0.1543, 0.3001, 0), 'C0': (71, 96, -0.2598, 0.5720, 0)},
    'hier114': {'rho_geo': (327, 406, -0.1193, 0.2352, 0), 'PE': (327, 406, -0.1177, 0.2343, 3), 'PN': (327, 406, -0.1193, 0.2352, 0), 'PEN': (327, 406, -0.1177, 0.2343, 3), 'rho_S2': (327, 406, -0.0354, 0.2652, 0), 'rho_cov_c': (334, 406, -0.0697, 0.2521, 0), 'C0': (336, 406, -0.0788, 0.1940, 0)},
}


# ---------------- pure functions ----------------
def test_01_resonance_vectors_and_lines():
    ks = FC.resonance_vectors()
    assert len(ks) == 20 and len(set(ks)) == 20
    assert all(0 < abs(a) + abs(b) <= 4 and (a > 0 or (a == 0 and b > 0)) for a, b in ks)
    om = (0.21, 0.34)
    lines = FC.lines_of_primitive(om)
    assert len({(a, b, n) for a, b, n, _d, _o in lines}) == len(lines)
    for k1, k2, n, d, order in lines:
        assert d == pytest.approx(n - (k1 * om[0] + k2 * om[1])) and abs(d) < 1.0 and order <= abs(k1) + abs(k2)
    # the line 2 omega_1 = n is given by (1, 0), (2, 0), ...: it keeps the lowest order
    assert {(a, b, n): o for a, b, n, _d, o in lines}[(1, 0, 0)] == 1
    assert {(a, b, n): o for a, b, n, _d, o in lines}[(2, 0, 1)] == 2
    # a record of 3 circuits, m = (2, 1): n is admitted only when n + k . m is a multiple of 3
    for k1, k2, n, _d, _o in FC.lines_of_primitive(om, 3, (2, 1)):
        assert (n + 2 * k1 + k2) % 3 == 0
    assert not FC.on_a_line(om) and FC.on_a_line((0.25, 0.37)) and FC.on_a_line((0.2, 0.3))
    assert FC.on_a_line((0.21, 0.37))                          # 3 omega_1 + omega_2 = 1
    assert FC.on_a_line((0.25, 0.37), 3, (2, 1))              # 1 + (4, 0) . (2, 1) = 9: a line of the primitive orbit
    assert not FC.on_a_line((0.25, 0.37), 3, (1, 1))          # 1 + (4, 0) . (1, 1) = 5: not a line of the primitive orbit


def test_02_half_weight_level():
    assert FC.half_weight_level([5.0, 1.0, 3.0, 2.0], [0.25, 0.25, 0.25, 0.25]) == 3.0
    assert FC.half_weight_level([5.0, 1.0, 3.0, 2.0], [0.6, 0.1, 0.2, 0.1]) == 5.0
    assert FC.half_weight_level([5.0, 1.0], [0.4, 0.6]) == 1.0


def test_03_rho_S2_by_hand():
    # diagonal twist: the nearest admissible pair is found by hand
    om, sg, tau, U, kap = (0.21, 0.34), (1, 1), np.array([[2.0, 0.0], [0.0, -1.0]]), 3.0, 0.5
    best = math.inf
    for k1, k2 in FC.resonance_vectors():
        x = k1 * om[0] + k2 * om[1]
        d = round(x) - x
        for j, a in enumerate((2.0 * k1, -1.0 * k2)):
            if a != 0 and d / a >= 0:
                best = min(best, d / a)
    assert FC.rho_S2(om, sg, tau, U, kap) == pytest.approx(math.sqrt(best / (2 * math.pi * kap)))
    assert math.isnan(FC.rho_S2(om, (1, 0), tau, U, kap)) and math.isnan(FC.rho_S2(om, sg, tau, -1.0, kap))
    assert math.isnan(FC.rho_S2(om, sg, tau, U, 0.0)) and math.isnan(FC.rho_S2((math.nan, 0.3), sg, tau, U, kap))


def test_04_caps_ties_and_undefined():
    assert FC.cap_E(300.0, 1.5) == pytest.approx(0.005) and FC.cap_N(0.001, 5.0) == pytest.approx(0.005)
    assert FC.capped(0.03, 0.005) == 0.005 and FC.capped(0.001, 0.005) == 0.001 and FC.capped(0.03, 0.005, 0.002) == 0.002
    assert FC.capped(0.005, 0.005) == 0.005 and not FC.cap_binds(0.005, 0.005)        # a tie does not bind
    assert FC.cap_binds(0.03, 0.005) and not FC.cap_binds(0.001, 0.005)
    assert FC.capped(math.inf, 0.005) == 0.005 and FC.cap_binds(math.inf, 0.005)      # "no limit found": the cap gives the radius
    for bad in (math.nan, None, -1.0):
        assert math.isnan(FC.capped(bad, 0.005)) and not FC.cap_binds(bad, 0.005)
    for bad in (math.nan, 0.0, -2.0, math.inf, None):
        assert math.isnan(FC.cap_E(bad)) and math.isnan(FC.cap_N(bad))
    assert math.isnan(FC.capped(0.01, math.nan)) and not FC.cap_binds(0.01, math.nan)
    assert math.isnan(FC.N3(0.0, 1.0)) and math.isnan(FC.N3(1.0, -1.0)) and math.isnan(FC.N3(None, 1.0))
    assert FC.N3(4.0, 0.25) == pytest.approx(1.0)


def test_05_radii_of_orbit_and_primary():
    r = FC.radii_of_orbit(0.03, 0.02, 0.025, 300.0, 0.002, c_e=1.5, c_n=5.0)
    assert r["PE"] == pytest.approx(0.005) and r["PN"] == pytest.approx(0.01) and r["PEN"] == pytest.approx(0.005)
    assert r["PE_binds"] and r["PN_binds"] and r["rho_cov_c_PN"] == pytest.approx(0.01)
    assert FC.primary(0.03, 300.0, 0.002, "PN", 1.5, 5.0) == pytest.approx(0.01)
    assert FC.primary(0.03, 300.0, 0.002, "PE", 1.5, 5.0) == pytest.approx(0.005)
    assert FC.primary(0.03, 300.0, 0.002, "rho_geo") == 0.03
    assert math.isnan(FC.primary(0.03, 300.0, math.nan, "PN")) and FC.primary(0.03, math.nan, 0.002, "PN", 1.5, 5.0) == pytest.approx(0.01)
    with pytest.raises(ValueError):
        FC.primary(0.03, 300.0, 0.002, "other")


def test_06_scope_and_rule():
    s = FC.scope("stable", "ok", (0.21, 0.34))
    assert s["in_scope"] and s["turns_of_slower_angle"] == pytest.approx(420.0)
    assert not FC.scope("unstable", "ok", (0.21, 0.34))["in_scope"]
    assert not FC.scope("stable", "near_resonance", (0.21, 0.34))["in_scope"]
    assert not FC.scope("stable", "ok", (0.002, 0.37))["in_scope"]            # an angle nearer than 0.003 to 0
    assert not FC.scope("stable", "ok", (0.21, 0.498))["in_scope"]            # nearer than 0.003 to 1/2
    assert not FC.scope("stable", "ok", (0.009, 0.37))["in_scope"]            # 18 turns in 2,000 periods
    assert FC.scope("stable", "ok", (0.009, 0.37), horizon=8000)["in_scope"]
    assert not FC.scope("stable", "ok", (0.25, 0.37))["in_scope"]             # on the line 4 omega_1 = 1
    assert FC.predict_regular(0.01, 0.02) is True and FC.predict_regular(0.03, 0.02) is False
    assert FC.predict_regular(0.02, 0.02) is True                             # a tie counts as regular
    assert FC.predict_regular(1e-9, 0.02, linearly_stable=False) is False
    assert FC.predict_regular(0.01, math.nan) is None and FC.predict_regular(0.01, 0.02, in_scope=False) is None
    assert FC.predict_regular(0.01, math.inf) is True


def test_07_measured_radius():
    rho = [1e-4, 1e-3, 1e-2, 1e-1]
    r, code = FC.measured_radius(rho, [1.0, 1.0, 0.75, 0.25])
    assert code == 0 and r == pytest.approx(10 ** (-2 + 0.5))
    assert FC.measured_radius(rho, [0.4, 1.0, 1.0, 0.0]) == (pytest.approx(1e-4 / 3), -1)
    assert FC.measured_radius(rho, [1.0, 1.0, 1.0, 0.5]) == (pytest.approx(0.3), 1)
    # the lowest crossing counts: a later recovery does not move the radius
    assert FC.measured_radius(rho, [1.0, 0.25, 1.0, 0.0])[0] == pytest.approx(10 ** (-4 + 2 / 3))
    from rfi import neighbourhood as nb
    rng = np.random.default_rng(5)
    for _ in range(200):
        sh = rng.integers(0, 33, 9) / 32.0
        rr = np.geomspace(1e-5, 1e-1, 9)
        ref = nb.regular_radius([{"rho": a, "share": b} for a, b in zip(rr, sh)])["rho_50"]
        got, code = FC.measured_radius(rr, sh)
        if ref is None:
            assert code == 1
        elif ref == 0.0:
            assert code == -1
        else:
            assert code == 0 and got == pytest.approx(ref, rel=1e-12)


def test_08_scores_by_hand():
    # two orbits, rungs 1e-3, 1e-2, 1e-1; rho_50 = 10^-2.5 and 10^-1.5
    rho50, code = [10 ** -2.5, 10 ** -1.5], [0, 0]
    po = [0, 0, 0, 1, 1, 1]
    pr = [1e-3, 1e-2, 1e-1, 1e-3, 1e-2, 1e-1]
    ps = [1.0, 0.0, 0.0, 1.0, 1.0, 0.0]
    near = FC.near_pairs(rho50, po, pr)
    assert list(near) == [True, True, False, False, True, True]
    sc = FC.score_set(rho50, code, [0.02, 0.02], po, pr, ps)
    # orbit 0: 1e-3 right, 1e-2 wrong (predicted regular); orbit 1: 1e-2 right, 1e-1 right
    assert (sc["near_pairs"], sc["near_right"]) == (4, 3)
    assert sc["median_x"] == pytest.approx(np.median([math.log10(10 ** -2.5 / 0.02), math.log10(10 ** -1.5 / 0.02)]))
    assert sc["within_factor_2"] == 1
    assert FC.score_set(rho50, [0, 1], [0.02, 0.02], po, pr, ps)["scored"] == 1          # a censored radius has no x
    assert FC.score_set(rho50, code, [0.02, math.nan], po, pr, ps)["near_pairs"] == 2    # an abstention is not scored
    cut = FC.refit_one_radius(rho50, po, pr, ps)
    assert cut == pytest.approx(math.sqrt(1e-3 * 1e-2))       # 3 of 4 right at two cuts; the smaller is taken
    assert FC.x_value(0.01, 0, 0.02) == pytest.approx(math.log10(0.5)) and math.isnan(FC.x_value(0.01, 1, 0.02))
    assert math.isnan(FC.x_value(0.01, 0, math.inf)) and math.isnan(FC.x_value(0.01, 0, 0.0))


def test_09_pareto_front_gives_the_same_maximum():
    rng = np.random.default_rng(3)
    pts = np.abs(rng.standard_normal((500, 2)))
    front = FC.pareto_front(pts)
    assert len(front) < len(pts)
    for a in np.abs(rng.standard_normal((50, 2))):
        assert (pts @ a).max() == pytest.approx((front @ a).max(), rel=1e-14)


def test_10_cloud_is_the_registered_design():
    d = FC.cloud_directions(FC.GEO_SEED, FC.GEO_NDIR)
    z = np.random.default_rng([20261228, 1]).standard_normal((128, 4))
    assert d.shape == (128, 4) and np.allclose(d, z / np.linalg.norm(z, axis=1)[:, None], atol=0, rtol=1e-15)
    assert FC.cloud_directions(FC.COV_SEED, FC.COV_NDIR).shape == (512, 4)
    assert FC.F_ORDER == {1: 0.25, 2: 0.25, 3: 0.5, 4: 1.0} and FC.C_E == 1.41


def test_11_normalising_map_against_frozen_code():
    from rfi import normal_form as nf
    for seed in range(4):
        om, sg = (0.137 + 0.01 * seed, 0.291), (1, -1 if seed % 2 else 1)
        tau = np.array([[0.7, -0.2], [-0.2, 0.4 + 0.1 * seed]])
        P1, P2, P3 = nf.synthetic_map_jet(om, sg, tau, seed=seed)
        ref = nf.birkhoff(P1, P2, P3, nf.JS_STD)
        got = FC.normalising_map(P1, P2, P3, nf.JS_STD)
        assert got["h3_max"] == pytest.approx(ref["h3_max"], rel=1e-9) and got["h2_max"] == pytest.approx(ref["h2_max"], rel=1e-9)
        assert got["sigma"] == list(ref["sigma"]) and np.allclose(got["omega"], om, atol=1e-10)
        assert np.allclose(got["tau"], tau, atol=1e-9)             # the twist put into the synthetic map comes back
        assert got["quadratic_left"] < 1e-10 and len(got["terms3"]) == 72
    # a pure twist map needs no change of variables
    T1, T2, T3 = nf.twist_map_jet((0.137, 0.291), (1, 1), np.array([[0.7, -0.2], [-0.2, 0.4]]))
    assert FC.normalising_map(T1, T2, T3, nf.JS_STD)["h3_max"] < 1e-10


def test_12_guard_refuses_blind_and_unknown_orbits():
    for bad in ("hpro114-P0", "hpro114-T0003", "hier114-T0001", "lag111-T0007", "an orbit that is in no development table"):
        with pytest.raises(RuntimeError):
            J.guard(bad)
    J.guard("hier114-P0")
    J.guard("lag111-P0")
    with pytest.raises(SystemExit):
        J.workers(5)


# ---------------- stored development files ----------------
def test_13_development_scores_of_the_table_are_reproduced():
    sets, _ = D.seven_sets(c_n=5.12, c_e=1.41)
    for name, exp in EXPECTED.items():
        S = sets[name]
        for radius, (right, pairs, med, hw, nbind) in exp.items():
            sc = S.score(S.refit()) if radius == "C0" else S.score(radius)
            assert (sc["near_right"], sc["near_pairs"]) == (right, pairs), (name, radius)
            assert sc["median_x"] == pytest.approx(med, abs=5e-4) and sc["half_width"] == pytest.approx(hw, abs=5e-4), (name, radius)
            if radius in ("PE", "PN"):
                cap = S.radii["cap_E" if radius == "PE" else "cap_N"]
                assert sum(FC.cap_binds(a, b) for a, b in zip(S.radii["rho_geo"], cap)) == nbind, (name, radius)
    means = {r: np.mean([EXPECTED[s][r][0] / EXPECTED[s][r][1] for s in J.SEVEN]) for r in ("rho_geo", "PE", "PN")}
    assert means["rho_geo"] == pytest.approx(0.8047, abs=5e-5) and means["PE"] == pytest.approx(0.8195, abs=5e-5)
    assert means["PN"] == pytest.approx(0.8136, abs=5e-5)


def test_14_constants_from_the_tuning_half():
    _, tabs = D.seven_sets()
    lag = tabs["lagrange"]
    t = lag[lag.half == "tuning"]
    assert len(t) == 24 and (lag.half == "scoring").sum() == 24 and (lag.half == "pilot").sum() == 7
    c_n = D.tune_constant(t.rho50, t.rho_geo, t.N3)
    c_e = D.tune_constant(t.rho50, t.rho_geo, 1.0 / t.E_perp)
    assert float("%.3g" % c_n) == FC.C_N == 5.12 and float("%.3g" % c_e) == FC.C_E == 1.41
    x = np.log10(t.rho50 / np.minimum(t.rho_geo, c_n * t.N3))
    assert abs(np.median(x)) < 1e-9


def test_15_radii_of_two_orbits_equal_the_stored_ones():
    import j02_recompute as R2
    hp = R2.prep_rows("hier114", {"hier116-D000"})["hier116-D000"]
    row = R2.one_orbit(dict(hp, set="hier114"))
    pred = {o["id"]: o for o in json.loads((J.R116 / "dev_predictions.json").read_text())["orbits"]}["hier116-D000"]
    assert row["rho_geo"] == pytest.approx(pred["prediction"]["rho_geo"], rel=1e-9)
    assert row["rho_S2"] == pytest.approx(pred["prediction"]["rho_S2"], rel=1e-9)
    assert row["rho_cov_c"] == pytest.approx(pred["prediction"]["rho_cov_c"], rel=1e-9)
    assert row["E_perp"] == pytest.approx(pred["E_perp"], rel=1e-9) and row["N3"] == pytest.approx(pred["N3"], rel=1e-9)
    assert row["h3_max"] == pytest.approx(hp["twist"]["h3_max"], rel=1e-9) and row["K"] == 1 and row["nf_quadratic_left"] < 1e-6
    wk = hp["work"]
    nfm = FC.h3_max_of_record(np.concatenate([np.ravel(wk["q0"]), np.ravel(wk["v0"])]), wk["masses"], wk["period"], wk["relative_rotation"])
    assert np.allclose(nfm["tau"], hp["twist"]["tau"], rtol=1e-8, atol=1e-10) and nfm["sigma"] == hp["twist"]["sigma"]
    lp = R2.prep_rows("lagrange", {"lag111-P1"})["lag111-P1"]
    row = R2.one_orbit(dict(lp, set="lagrange"))
    import pandas as pd
    fr = pd.read_csv(J.R115 / "frames.csv").set_index("id").loc["lag111-P1"]
    assert row["rho_geo"] == pytest.approx(fr.rho_geo, rel=1e-9) and row["E_perp"] == pytest.approx(fr.E_perp, rel=1e-9)
    assert row["h3_max"] == pytest.approx(lp["twist"]["h3_max"], rel=1e-9)
    assert row["n_turning"] == 2                      # pericentre and apocentre of a Lagrange orbit are left out


def test_16_a_record_of_three_circuits():
    import j02_recompute as R2
    import pandas as pd
    fr = pd.read_csv(J.R115 / "frames.csv")
    oid = sorted(fr[fr["set"] == "R3"].id)[0]
    p = R2.prep_rows("R3", {oid})[oid]
    cov = FC.cover_of_record(p["orb"], p["twist"]["omega"])
    assert cov["K"] == 3 and [v % 3 for v in cov["m"]] == [2, 1] and cov["angle_defect"] < 1e-8 and cov["alignment"] > 1 - 1e-8
    assert cov["mismatch"][3] < FC.K_TOL < cov["mismatch"][2]
    p = R2.prep_rows("hier114", {"hier116-D001"})["hier116-D001"]
    assert FC.cover_of_record(p["orb"], p["twist"]["omega"])["K"] == 1


def test_17_the_module_states_the_outcome_of_the_rule():
    f = J.OUT / "rule.json"
    if not f.exists():
        pytest.skip("results/118_cap_judge/rule.json is not there (run j04_rule.py)")
    rule = json.loads(f.read_text())
    assert rule["constants"]["c_N_three_digits"] == FC.C_N
    assert rule["rule"]["choice"] == FC.PRIMARY_BY_RULE == "PN"
    assert FC.PRIMARY_OF_LOGBOOK_ENTRY_17 == "PE"            # the coordinator's later decision, recorded in the module
    with pytest.raises(TypeError):
        FC.primary(0.03, 300.0, 0.002)                       # no default: the caller names the primary
    assert rule["rule"]["caps_that_remain"] == ["PE", "PN"] and rule["rule"]["b"]["interval_contains_0"] is True
    for s, exp in EXPECTED.items():
        for r, (right, pairs, _m, _h, _b) in exp.items():
            assert (rule["table"][s][r]["near_right"], rule["table"][s][r]["near_pairs"]) == (right, pairs)
