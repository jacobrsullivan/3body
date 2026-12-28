"""Tests of experiment 106 (judge). DEVELOPMENT PHASE.

Run from the campaign folder:
    .env/bin/python -m pytest experiments/106_refine_judge/test_candidates.py -q -p no:cacheprovider

They need the outputs of steps 1 and 2 (results/106_refine_judge/predictions.csv, scores.json).
The last test recomputes the judge's headline table from the functions of candidates.py.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np
import pandas as pd
import pytest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True

import candidates as C  # noqa: E402
import j_lib as J  # noqa: E402
from j01_predictions import mode_projections  # noqa: E402


@pytest.fixture(scope="module")
def data():
    df = J.load_orbits()                       # asserts that no development orbit is a test orbit
    P = pd.read_csv(J.OUT / "predictions.csv")
    assert (P["orbit_id"].values == df["orbit_id"].values).all()
    return df, P


def _twist(row):
    return ((row["omega_1"], row["omega_2"]), (int(row["sigma_1"]), int(row["sigma_2"])),
            np.array([[row["tau_11"], row["tau_12"]], [row["tau_21"], row["tau_22"]]]), float(row["U"]))


def test_resonance_vectors():
    ks = C.resonance_vectors()
    assert len(ks) == 20 and len(set(ks)) == 20
    assert all(0 < abs(a) + abs(b) <= 4 for a, b in ks)
    assert all(a > 0 or (a == 0 and b > 0) for a, b in ks)


def test_no_development_orbit_is_a_test_orbit(data):
    df, _ = data
    assert not (set(df["orbit_id"]) & J.test_orbit_id_strings())
    assert len(J.test_orbit_id_strings()) > 2000


def test_rho_S2_equals_the_stored_value_for_441_rows(data):
    df, _ = data
    for _, r in df.iterrows():
        om, sg, tau, U = _twist(r)
        s2, _pair = C.twist_reach(om, sg, tau, U)
        assert abs(s2 / r["S2"] - 1) < 1e-12
        assert abs(C.rho_S2(om, sg, tau, U, r["kappa_exact"]) / r["rho_S2"] - 1) < 1e-12


def test_rho_self_never_below_rho_S2_and_differs_for_69_rows(data):
    df, _ = data
    n = 0
    for _, r in df.iterrows():
        om, sg, tau, U = _twist(r)
        a, b = C.rho_S2(om, sg, tau, U, r["kappa_exact"]), C.rho_self(om, sg, tau, U, r["kappa_exact"])
        assert b >= a * (1 - 1e-12)
        n += abs(b / a - 1) > 1e-9
    assert n == 69


def test_own_action_rule_on_a_made_up_orbit():
    # omega_1 = 0.01: the pair (k = (1, 0), mode 2) is reached through tau_12 alone.
    om, sg, U = (0.01, 0.30), (-1, -1), 2.0
    tau = np.array([[1e-3, 50.0], [50.0, 1e-3]])
    s2, pair = C.twist_reach(om, sg, tau, U, own_action_only=False)
    assert pair == (1, 0, 0, 2) and math.isclose(s2, 0.01 / 50.0 / U)
    s2s, pair_s = C.twist_reach(om, sg, tau, U, own_action_only=True)
    assert pair_s[3] != 2 or pair_s[1] != 0
    assert s2s > s2
    # no admissible pair: tau = 0
    assert math.isnan(C.twist_reach(om, sg, np.zeros((2, 2)), U)[0])
    assert math.isnan(C.rho_S2(om, sg, np.zeros((2, 2)), U, 1.0))
    assert math.isnan(C.rho_S2(om, (1, 0), tau, U, 1.0))           # bad sign
    assert math.isnan(C.rho_S2(om, sg, tau, -1.0, 1.0))            # bad U


def test_primitive_lines():
    om = (0.01, 0.30)
    one = {(a, b, n): (d, o) for a, b, n, d, o in C.primitive_lines(om, 1, (0, 0))}
    assert one[(1, 0, 0)][1] == 1 and math.isclose(one[(1, 0, 0)][0], -0.01)
    assert (1, 0, 1) in one                                         # the far line of k = (1, 0)
    three = {(a, b, n): (d, o) for a, b, n, d, o in C.primitive_lines(om, 3, (2, 1))}
    # k = (1, 0): admitted n have n + 2 divisible by 3: n = 1 and n = -2, not n = 0
    assert (1, 0, 1) in three and (1, 0, -2) in three
    # the line omega_1 = 0 is reached only by k = (3, 0), n = 0: order 3 on the primitive orbit
    assert (3, 0, 0) in three and three[(3, 0, 0)][1] == 3
    assert all(not (a == 1 and b == 0 and n == 0) for a, b, n in three)
    # every admitted line satisfies the divisibility rule
    for (a, b, n) in three:
        assert (n + 2 * a + b) % 3 == 0
    assert not C.sits_on_a_line(om) and C.sits_on_a_line((0.25, 0.30)) and C.sits_on_a_line((0.0, 0.30))
    assert C.sits_on_a_line((0.25, 0.30), 3, (2, 1))        # k = (4, 0), n = 1: 1 + 8 is divisible by 3
    assert not C.sits_on_a_line((0.5, 0.30), 3, (2, 1))     # k = (2, 0), n = 1: 1 + 4 is not; k = (4, 0), n = 2: 2 + 8 is not


def test_radius_at_share():
    level = np.array([4.0, 1.0, 0.25, -1.0])
    wt = np.array([0.25, 0.25, 0.25, 0.25])
    assert math.isclose(C.radius_at_share(level, wt, 0.5), 1.0)       # two rays lost at rho <= 1
    assert math.isclose(C.radius_at_share(level, wt, 0.25), 0.5)
    assert C.radius_at_share(level, wt, 1.0) == math.inf              # one ray is never lost
    assert C.radius_at_share(np.array([-1.0, -2.0]), np.array([0.5, 0.5])) == math.inf


def test_predict_regular():
    assert C.predict_regular(1e-3, 2e-3) == 1 and C.predict_regular(3e-3, 2e-3) == 0
    assert C.predict_regular(1e-3, math.inf) == 1
    assert C.predict_regular(1e-3, 2e-3, linearly_stable=False) == 0
    assert C.predict_regular(1e-3, math.nan) is None
    assert C.predict_regular(1e-3, 2e-3, twist_ok=False) is None


def test_cloud_candidates_reproduce_predictions_csv(data):
    df, P = data
    pick = []
    for s in ["opened", "R4", "pilot2", "R3", "R2b", "pilot1"]:
        pick += list(np.flatnonzero((df["set"] == s).to_numpy())[[0, 7, 19]])
    for i in pick:
        r = df.iloc[i]
        om, sg, tau, U = _twist(r)
        c, w, *_ = mode_projections(r["set"], r["orbit_id"])
        K, m = int(P["K"][i]), (int(P["m_1"][i]), int(P["m_2"][i]))
        assert abs(C.rho_geo(om, sg, tau, U, c, w, K, m) / P["rho_geo"][i] - 1) < 1e-9
        assert abs(C.rho_cov(om, sg, tau, c, w) / P["rho_cov"][i] - 1) < 1e-9
        assert abs(C.rho_cov(om, sg, tau, c, w, C.COV_C_TUNED) / P["rho_cov_c"][i] - 1) < 1e-9
        # U cancels in rho_geo; with no fraction and one circuit rho_geo uses near and far lines
        assert abs(C.rho_geo(om, sg, tau * U, 1.0, c / math.sqrt(U), w, K, m) / P["rho_geo"][i] - 1) < 1e-9


def test_headline_table_is_reproduced_from_the_functions(data):
    """rho_S2, a L^b, rho_self and rho_geo are recomputed for every scored orbit from
    candidates.py and scored with j_lib; the numbers must equal results/106_refine_judge/scores.json."""
    df, P = data
    D = J.Data(df, J.load_shares())
    S = json.loads((J.OUT / "scores.json").read_text())["labels"]["v2"]
    scored = df["set"].isin(["opened", "R4", "pilot2", "R3", "R2b"]).to_numpy()
    pred = {k: np.full(len(df), np.nan) for k in ["rho_S2", "aLb", "rho_self", "rho_geo"]}
    for i in np.flatnonzero(scored):
        r = df.iloc[i]
        om, sg, tau, U = _twist(r)
        pred["rho_S2"][i] = C.rho_S2(om, sg, tau, U, r["kappa_exact"])
        pred["rho_self"][i] = C.rho_self(om, sg, tau, U, r["kappa_exact"])
        pred["aLb"][i] = C.rho_aLb(r["L"])
        c, w, *_ = mode_projections(r["set"], r["orbit_id"])
        pred["rho_geo"][i] = C.rho_geo(om, sg, tau, U, c, w, int(P["K"][i]), (int(P["m_1"][i]), int(P["m_2"][i])))
    pred["rho_cov_c"] = P["rho_cov_c"].to_numpy(float)          # checked on 18 orbits in the test above
    for k, p in pred.items():
        for s in J.SCORE_SETS:
            st = J.set_stats(D, p, s)
            ref = S[k]["sets"][s]
            for q in ["median", "p16", "p84", "half_width", "spearman_all", "near_acc"]:
                assert abs(st[q] - ref[q]) < 1e-9, (k, s, q, st[q], ref[q])
            assert st["near_pairs"] == ref["near_pairs"]
        t = J.transfer(D, p)
        for q in ["sd_med", "range_med", "pooled_half_width", "pooled_p68"]:
            assert abs(t[q] - S[k]["transfer"][q]) < 1e-9, (k, q)
    # the printed headline values
    assert round(S["rho_S2"]["transfer"]["sd_med"], 3) == 0.151 and round(S["rho_geo"]["transfer"]["sd_med"], 3) == 0.057
    assert [S["rho_geo"]["sets"][s]["near_pairs"] for s in J.SCORE_SETS] == [278, 96, 61, 130, 196, 74]
    assert round(S["rho_geo"]["sets"]["R4"]["near_acc"], 3) == 0.823 and round(S["rho_S2"]["sets"]["R4"]["near_acc"], 3) == 0.885
