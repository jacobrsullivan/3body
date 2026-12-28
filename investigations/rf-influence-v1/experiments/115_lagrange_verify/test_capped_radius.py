"""Tests of experiment 115 (DEVELOPMENT PHASE). Run from the campaign folder:
    .env/bin/python -B -m pytest experiments/115_lagrange_verify/test_capped_radius.py -q -p no:cacheprovider
Tests 1 to 7 need numpy only. Tests 8 to 12 read stored development files and integrate one
period of pilot orbits of the Lagrange family (never a reserved test orbit).
"""
import math
import pathlib
import sys

import numpy as np
import pytest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True

import capped_radius as CR  # noqa: E402
import v_lib as V  # noqa: E402


# ---------------- pure functions ----------------
def test_min_and_ties():
    assert CR.rho_capped(0.03, 300.0, 1.5) == pytest.approx(0.005)
    assert CR.rho_capped(0.001, 300.0, 1.5) == 0.001
    assert CR.rho_capped(0.005, 300.0, 1.5) == pytest.approx(0.005)          # tie: the common value
    assert not CR.cap_binds(1.5 / 300.0, 300.0, 1.5)                          # a tie does not count as binding
    assert CR.cap_binds(0.03, 300.0, 1.5) and not CR.cap_binds(0.001, 300.0, 1.5)
    assert CR.C_E == 1.41


def test_undefined_cases():
    assert math.isnan(CR.rho_capped(math.nan, 300.0))
    assert math.isnan(CR.rho_capped(None, 300.0))
    assert math.isnan(CR.rho_capped(0.01, math.nan))
    assert math.isnan(CR.rho_capped(0.01, 0.0))
    assert math.isnan(CR.rho_capped(0.01, -3.0))
    assert math.isnan(CR.rho_capped(0.01, math.inf))
    assert math.isnan(CR.rho_capped(-0.01, 300.0))
    assert CR.rho_capped(math.inf, 300.0, 1.5) == pytest.approx(0.005)       # "no limit found": the cap gives the radius
    for bad in (0.0, -1.0, math.nan, math.inf):
        with pytest.raises(ValueError):
            CR.rho_capped(0.01, 300.0, bad)


def test_yes_no_rule():
    assert CR.predict_regular(0.004, 0.03, 300.0, c_e=1.5) is True
    assert CR.predict_regular(0.005, 0.03, 300.0, c_e=1.5) is True            # tie counts as regular
    assert CR.predict_regular(0.006, 0.03, 300.0, c_e=1.5) is False
    assert CR.predict_regular(1e-9, 0.03, 300.0, linearly_stable=False) is False
    assert CR.predict_regular(1e-3, math.nan, 300.0) is None
    assert CR.predict_regular(1e-3, 0.03, 300.0, in_scope=False) is None


def test_pareto_keeps_every_maximiser():
    rng = np.random.default_rng(5)
    h = np.abs(rng.standard_normal((4000, 2)))
    p = V.pareto(h)
    assert len(p) < len(h)
    a = np.abs(rng.standard_normal((500, 2)))
    assert np.allclose((a @ h.T).max(axis=1), (a @ p.T).max(axis=1), rtol=0, atol=1e-13)
    a = np.array([[1.0, 0.0], [0.0, 1.0]])                                    # the two axes as well
    assert np.allclose((a @ h.T).max(axis=1), (a @ p.T).max(axis=1))


def test_level_at_half_weight_rule():
    v = np.array([5.0, 1.0, 3.0, 2.0])
    assert V.level_at_half_weight(v, np.full(4, 0.25)) == 3.0                 # 5, 3 hold exactly 1/2
    assert V.level_at_half_weight(v, np.array([0.1, 0.1, 0.1, 0.7])) == 2.0
    assert V.level_at_half_weight(v, np.array([0.6, 0.1, 0.2, 0.1])) == 5.0


def test_label_and_radius_rules():
    rec = {"status": "completed", "horizons": {"2000": {"alive": True, "megno": 2.0, "energy_err": 1e-12, "excursion": 0.3}},
           "linear": {"2000": {"span": 2000, "excursion": 0.11}}}
    assert V.label_v2(rec, 2000) == "regular_near"
    rec["horizons"]["2000"]["excursion"] = 0.34
    assert V.label_v2(rec, 2000) == "regular_not_near" and V.label_v2(rec, 2000, near_on=False) == "regular_near"
    rec["horizons"]["2000"]["megno"] = 3.01
    assert V.label_v2(rec, 2000) == "lost"
    assert V.label_v2({"status": "escape", "horizons": {"2000": {"alive": False}}}, 2000) == "lost"
    v, c = V.rho50_from_curve([1e-3, 1e-2, 1e-1], [1.0, 0.75, 0.25])
    assert c == 0 and v == pytest.approx(10 ** -1.5)
    assert V.rho50_from_curve([1e-3, 1e-2], [0.4, 0.9]) == (pytest.approx(1e-3 / 3), -1)
    assert V.rho50_from_curve([1e-3, 1e-2], [0.9, 0.5]) == (pytest.approx(3e-2), 1)
    # the LOWEST fall counts
    assert V.rho50_from_curve([1, 2, 4, 8], [1.0, 0.0, 1.0, 0.0])[0] == pytest.approx(math.sqrt(2.0))


def test_scoring_definitions():
    S = V.Scored(["a", "b"], [1e-2, 1e-3], [0, 0], [0, 0, 0, 1, 1], [3e-3, 1e-2, 1e-1, 1e-3, 3e-3], [1.0, 0.5, 0.0, 0.5, 0.0])
    assert list(S.near) == [False, True, False, True, True]
    assert S.near_counts([1e-2, 1e-3]) == (3, 3)
    assert S.near_counts([1e-2, 1e-2]) == (3, 2)
    assert np.allclose(S.x([1e-3, 1e-3]), [1.0, 0.0])
    assert V.spearman([1, 2, 3, 4], [10, 20, 30, 50]) == pytest.approx(1.0)


# ---------------- stored development files ----------------
def _pilot(i):
    p = [r for r in V.read_jsonl(V.R111 / "pilot_prep.jsonl") if r["id"] == "lag111-P%d" % i][0]
    g = p["given"]
    V.assert_lagrange_allowed(p["id"], (g["beta"], g["q_m3_over_m2"], g["eccentricity"]))
    return p


def test_guards():
    with pytest.raises(RuntimeError):
        V.assert_lagrange_allowed("lag111-T000", (0.3, 0.5, 0.2))
    import lagrange_family as lf
    t = lf.test_params()[0]                                                   # parameters only; nothing is computed on it
    with pytest.raises(RuntimeError):
        V.assert_lagrange_allowed("lag113-D000", tuple(t))
    import pandas as pd
    master = pd.read_parquet(V.R104 / "dev_orbits.parquet")
    V.assert_not_reserved(set(master.orbit_id))                              # no development orbit is a reserved test orbit


def test_E_lin_of_a_pilot_orbit_equals_the_table_and_is_ordered():
    import pandas as pd
    p = _pilot(0)
    e, info = CR.E_lin_of_orbit(p["orb"], p["twist"]["omega"])
    fr = pd.read_csv(V.OUT / "frames.csv").set_index("id").loc["lag111-P0"]
    assert e == pytest.approx(fr.E_perp, rel=1e-9)
    assert info["turning_points"] == 2 and not info["report_apart"]
    assert fr.E_perp <= fr.E_turn * (1 + 1e-12) <= fr.E_full * (1 + 1e-3)
    assert fr.E_noise_min <= fr.E_perp_all * (1 + 1e-9) and fr.E_perp_all <= fr.E_full * (1 + 1e-3)


def test_E_lin_does_not_depend_on_where_the_record_starts():
    """A radius 'from the orbit alone' must not change when the same orbit is recorded from another
    starting phase (S3 of round 1 failed this). E_lin changes by up to about 1.5 % here, which is
    the sampling noise of the fixed cloud of 128 directions (rho_geo has the same noise); the test
    allows 3 %."""
    from rfi import dynamics as dyn
    p = _pilot(3)
    orb, om = p["orb"], p["twist"]["omega"]
    e0, _ = CR.E_lin_of_orbit(orb, om)
    for frac in (0.137, 0.5, 0.731):
        x = dyn.propagate(np.asarray(orb["state0"], float), np.asarray(orb["masses"], float), frac * orb["period"], 2)
        o2 = dict(orb, state0=[float(v) for v in x])
        e1, info = CR.E_lin_of_orbit(o2, om)
        assert e1 == pytest.approx(e0, rel=0.03), (frac, e0, e1)


def test_rule_of_experiment_113_jumps_when_the_record_starts_at_a_turning_point():
    """Pilot orbit P5 recorded from apocentre: with every evaluated phase kept (experiment 113's
    rule) the value is about 21 % above the value with the turning points left out; recorded from
    a quarter period the two rules agree."""
    from rfi import dynamics as dyn
    p = _pilot(5)
    orb, om = p["orb"], p["twist"]["omega"]
    out = {}
    for frac in (0.25, 0.5):
        x = dyn.propagate(np.asarray(orb["state0"], float), np.asarray(orb["masses"], float), frac * orb["period"], 2)
        fr = V.linear_frame(dict(orb, state0=[float(v) for v in x]), om)
        out[frac] = (V.E_lin(fr["c"], fr["w"], fr["pts_perp"]), V.E_lin(fr["c"], fr["w"], fr["pts_perp_all"]), fr["n_degenerate_phases"])
    assert out[0.25][2] == 0 and out[0.25][1] == pytest.approx(out[0.25][0], rel=1e-12)
    assert out[0.5][2] == 2 and out[0.5][1] > 1.15 * out[0.5][0]
    assert out[0.5][0] == pytest.approx(out[0.25][0], rel=0.03)


def test_E_lin_of_experiment_113_depends_on_the_starting_phase_through_rounding():
    """What this experiment found: with every evaluated phase kept (experiment 113's rule), the value
    for a record that starts at pericentre can differ from the value without the two turning points
    by about 20 %. The stored table shows it for at least 20 of the 55 orbits."""
    import pandas as pd
    fr = pd.read_csv(V.OUT / "frames.csv")
    fr = fr[fr["set"] == "lagrange"]
    assert len(fr) == 55
    r = fr.E_perp / fr.E_perp_all
    assert (r < 0.9).sum() >= 20 and r.min() > 0.78 and r.max() <= 1 + 1e-9
    assert ((fr.E_noise_max / fr.E_noise_min) > 1.15).all()


def test_headline_numbers_from_the_stored_tables():
    import v_data as D
    df, S = D.lagrange()
    assert len(df) == 55 and (df.code == 0).all()
    assert df.half.value_counts().to_dict() == {"tuning": 24, "scoring": 24, "pilot": 7}
    capped = np.array([CR.rho_capped(r, e) for r, e in zip(df.rho_geo, df.E_perp)])
    sc = (df.half == "scoring").to_numpy()
    assert S.near_counts(df.rho_geo.to_numpy(), sc) == (96, 67)
    assert S.near_counts(capped, sc) == (96, 77)
    assert S.near_counts(capped) == (220, 179)
    assert sum(CR.cap_binds(r, e) for r, e in zip(df.rho_geo, df.E_perp)) == 35
    cat, sets = D.catalogue()
    assert len(cat) == 307
    for c in (1.0, 1.41, 2.0):
        assert not any(CR.cap_binds(r, e, c) for r, e in zip(cat.rho_geo, cat.E_perp))
    d, Sc = sets["R3"]
    assert Sc.near_counts(d.rho_geo.to_numpy()) == (130, 115)
