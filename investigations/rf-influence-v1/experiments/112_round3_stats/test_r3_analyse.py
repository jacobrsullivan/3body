"""Tests of the round-3 analysis script (experiments/110_round3_test/r3_analyse.py) and of the
development stand-ins of experiment 112.

DEVELOPMENT PHASE. Every test uses hand-made tables or development orbits; no test orbit is
touched. Run from the campaign folder:
    .env/bin/python -m pytest experiments/112_round3_stats/test_r3_analyse.py -q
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
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
for p in (HERE, ROOT / "experiments" / "110_round3_test", ROOT / "src"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import st_lib as L  # noqa: E402

R = L.R
RUNGS = [1e-4, 3e-4, 1e-3, 3e-3, 1e-2]


def toy(shares_by_orbit, preds, stable=None, scope=None, n=32, extra_cols=None):
    """Tables from {orbit: [share per rung]} and {orbit: (P, rho_S2)}; rho_geo is given the value of P
    (the cap does not bind), unless a third number is supplied."""
    ids = list(shares_by_orbit)
    stable = stable or {}
    scope = scope or {}
    o = pd.DataFrame({"orbit": ids,
                      "linearly_stable": [stable.get(i, True) for i in ids],
                      "in_scope": [scope.get(i, stable.get(i, True)) for i in ids],
                      "m1": np.linspace(1.0, 2.0, len(ids)), "m2": np.linspace(2.0, 1.0, len(ids)),
                      "PE": [preds[i][0] for i in ids], "rho_S2": [preds[i][1] for i in ids],
                      "rho_geo": [preds[i][2] if len(preds[i]) > 2 else preds[i][0] for i in ids]})
    for k, v in (extra_cols or {}).items():
        o[k] = v
    rows = [(i, r, n, int(round(s * n))) for i in ids for r, s in zip(RUNGS, shares_by_orbit[i])]
    return o, pd.DataFrame(rows, columns=["orbit", "rho", "n", "n_regular"])


def test_read_rho50_first_downward_crossing_and_codes():
    v, c = R.read_rho50(RUNGS, [1, 1, 0.75, 0.25, 0])
    assert c == 0 and v == pytest.approx(math.sqrt(1e-3 * 3e-3))
    assert R.read_rho50(RUNGS, [0.4, 1, 1, 1, 1]) == (pytest.approx(1e-4 / 3), -1)
    assert R.read_rho50(RUNGS, [1, 1, 1, 1, 0.5]) == (pytest.approx(3e-2), 1)
    # the lowest crossing counts, not a later one
    v, c = R.read_rho50(RUNGS, [1, 0.25, 1, 0.25, 0])
    assert c == 0 and 1e-4 < v < 3e-4


def test_read_rho50_equals_the_campaign_reader_on_every_development_curve():
    from rfi import neighbourhood as nb
    sh = pd.read_parquet(L.MASTER / "dev_share_curves.parquet")
    n = 0
    for (_, _), g in sh.groupby(["set", "orbit_id"]):
        g = g.sort_values("rho")
        rows = [{"rho": float(r), "share": float(s)} for r, s in zip(g["rho"], g["share_v2_final"])]
        ref = nb.regular_radius(rows, 0.9)["rho_50"]
        want = (g["rho"].iloc[-1] * 3.0, 1) if ref is None else (g["rho"].iloc[0] / 3.0, -1) if ref == 0.0 else (ref, 0)
        got = R.read_rho50(g["rho"].to_numpy(), g["share_v2_final"].to_numpy())
        assert got[1] == want[1] and got[0] == pytest.approx(want[0], rel=1e-12)
        n += 1
    assert n == 441


def test_engine_vector_reader_equals_scalar_reader():
    rng = np.random.default_rng(5)
    share = rng.integers(0, 33, size=(200, 7)) / 32.0
    rungs = 10.0 ** (-3 + 0.25 * np.arange(7))
    E = R.Engine(rungs, share)
    for i in range(200):
        v, c = R.read_rho50(rungs, share[i])
        assert c == E.code[i] and v == pytest.approx(E.rho50[i], rel=1e-12)


def test_expanded_percentile_equals_numpy_on_the_repeated_sample():
    rng = np.random.default_rng(3)
    for _ in range(50):
        v = np.sort(rng.normal(size=12))
        w = rng.integers(0, 4, size=12)
        if w.sum() == 0:
            continue
        rep = np.repeat(v, w)
        for q in (16, 50, 84):
            assert R.expanded_percentile(v, w, q)[0] == pytest.approx(np.percentile(rep, q), abs=1e-12)


def test_near_pairs_and_near_accuracy_by_hand():
    # radius of orbit a: sqrt(1e-3 * 3e-3) = 1.73e-3; near pairs: 1e-3, 3e-3 (0.24 dex each), not 3e-4 (0.76 dex)
    o, s = toy({"a": [1, 1, 0.75, 0.25, 0], "b": [1, 1, 0.75, 0.25, 0]}, {"a": (2e-3, 5e-4), "b": (5e-3, 5e-3)})
    o, s = R.normalise_tables(o, s)
    rungs, share, _ = R.share_matrix(o["orbit"].tolist(), s)
    E = R.Engine(rungs, share)
    assert E.n_near.tolist() == [2.0, 2.0]
    # a with 2e-3: yes at 1e-3 (right), no at 3e-3 (right); with 5e-4: no at 1e-3 (wrong), no at 3e-3 (right)
    assert E.near_right(np.array([2e-3, 5e-3])).tolist() == [2.0, 1.0]
    assert E.near_right(np.array([5e-4, 5e-3])).tolist() == [1.0, 1.0]
    sc = R.Scorer(E, {"rho_geo": np.array([2e-3, 5e-3]), "rho_S2": np.array([5e-4, 5e-3])}, np.array([True, True]))
    W = np.ones((1, 2))
    assert sc.near(W, "rho_geo")[0] == pytest.approx(0.75) and sc.near(W, "rho_S2")[0] == pytest.approx(0.5)
    # one radius for both orbits: the cut between 1e-3 and 3e-3 is right on all four pairs
    assert sc.near(W, "C0")[0] == pytest.approx(1.0)
    assert sc.best_cut(W)[0] == pytest.approx(math.sqrt(1e-3 * 3e-3))
    assert E.x(np.array([2e-3, 5e-3]))[0] == pytest.approx(math.log10(math.sqrt(3e-6) / 2e-3))


def test_censored_radius_enters_with_its_coded_value():
    o, s = toy({"lo": [0.25, 0, 0, 0, 0], "hi": [1, 1, 1, 1, 1]}, {"lo": (1e-5, 1e-5), "hi": (1.0, 1.0)})
    o, s = R.normalise_tables(o, s)
    rungs, share, _ = R.share_matrix(o["orbit"].tolist(), s)
    E = R.Engine(rungs, share)
    assert E.code.tolist() == [-1, 1]
    assert E.rho50[0] == pytest.approx(1e-4 / 3) and E.rho50[1] == pytest.approx(3e-2)
    assert E.n_near.tolist() == [1.0, 1.0]            # only the nearest rung is within half a decade
    assert np.isnan(E.x(np.array([1e-5, 1.0]))).all()  # no x for a censored radius


def test_abstention_counts_as_wrong_and_infinity_says_yes_everywhere():
    o, s = toy({"a": [1, 1, 0.75, 0.25, 0]}, {"a": (float("nan"), float("inf"))})
    o, s = R.normalise_tables(o, s)
    rungs, share, _ = R.share_matrix(["a"], s)
    E = R.Engine(rungs, share)
    assert E.near_right(np.array([np.nan]))[0] == 0.0
    assert E.near_right(np.array([np.inf]))[0] == 1.0          # right at 1e-3, wrong at 3e-3
    assert E.confusion(np.array([np.nan]))[0].tolist() == [0.0, 2.0, 0.0, 3.0]   # wrong on all five pairs
    assert E.confusion(np.array([np.inf]))[0].tolist() == [3.0, 2.0, 0.0, 0.0]


def test_single_radius_is_the_best_of_all_cuts():
    o, s = L.stand_in("C2")
    o, s = R.normalise_tables(o, s)
    rungs, share, _ = R.share_matrix(o["orbit"].tolist(), s)
    E = R.Engine(rungs, share)
    brute = max(float(((E.rungs[None, :] <= c) == E.z)[E.near].mean()) for c in E.cuts)
    sc = R.Scorer(E, {"rho_geo": o["rho_geo"].to_numpy(), "rho_S2": o["rho_S2"].to_numpy()}, np.ones(E.n_orb, bool))
    assert sc.near(np.ones((1, E.n_orb)), "C0")[0] == pytest.approx(brute)
    assert len(E.cuts) == len(E.rungs) + 1 and E.cuts[0] == pytest.approx(E.rungs[0] / 2) and E.cuts[-1] == pytest.approx(E.rungs[-1] * 2)


def test_weights_give_the_same_as_an_explicit_resample():
    o, s = L.stand_in("C2")
    o, s = R.normalise_tables(o, s)
    ids = o["orbit"].tolist()
    rungs, share, _ = R.share_matrix(ids, s)
    E = R.Engine(rungs, share)
    preds = {R.PRIMARY: o["PE"].to_numpy(), R.COMPARATOR: o["rho_S2"].to_numpy()}
    scope = o["in_scope"].to_numpy()
    sc = R.Scorer(E, preds, scope, None, 3e-3)
    rng = np.random.default_rng(11)
    mem = np.flatnonzero(scope)
    for _ in range(5):
        pick = rng.choice(mem, size=len(mem))
        W = np.bincount(pick, minlength=E.n_orb)[None, :].astype(float)
        got = {k: float(v[0]) for k, v in sc.bar_statistics(W, W).items()}
        E2 = R.Engine(rungs, share[pick])
        s2 = R.Scorer(E2, {k: v[pick] for k, v in preds.items()}, np.ones(len(pick), bool), None, 3e-3)
        want = {k: float(v[0]) for k, v in s2.bar_statistics(np.ones((1, len(pick))), None).items()}
        for k in want:
            assert got[k] == pytest.approx(want[k], abs=1e-12), k


def test_mass_cells_are_equal_count_and_depend_on_coordinates_and_ids_only():
    rng = np.random.default_rng(2)
    u, v = rng.normal(size=96), rng.normal(size=96)
    ids = [f"o{i:03d}" for i in range(96)]
    c = R.mass_cells(u, v, ids)
    assert sorted(np.bincount(c).tolist()) == [6] * 16
    perm = rng.permutation(96)
    c2 = R.mass_cells(u[perm], v[perm], [ids[i] for i in perm])
    assert (c2 == c[perm]).all()
    # ties (equal masses) are broken by the id, so the result is still fixed
    c3 = R.mass_cells(np.ones(32), np.ones(32), [f"o{i:03d}" for i in range(32)])
    assert sorted(np.bincount(c3).tolist()) == [2] * 16


def test_orbit_level_outcome_with_negative_controls_by_hand():
    # three linearly stable in-scope orbits and two linearly unstable ones; reference distance 1e-3
    shares = {"s1": [1, 1, 1, 0.25, 0], "s2": [1, 1, 0.25, 0, 0], "s3": [1, 1, 1, 1, 0], "u1": [0, 0, 0, 0, 0], "u2": [1, 1, 1, 0, 0]}
    preds = {"s1": (2e-3, 2e-3), "s2": (2e-3, 2e-3), "s3": (5e-4, 5e-4), "u1": (9.0, 9.0), "u2": (9.0, 9.0)}
    o, s = toy(shares, preds, stable={"u1": False, "u2": False})
    d = dict(R.REGISTERED["A"], min_in_scope=1, min_class=1)
    res = R.analyse(o, s, "A", design=d, n_boot=50, n_perm=20)
    e = res["candidates"][R.PRIMARY]["orbit_level"]["0.001"]
    # measured yes: s1, s3, u2; predicted yes: s1, s2. tp = 1 (s1), fn = 2 (s3, u2), fp = 1 (s2), tn = 1 (u1)
    assert e["sensitivity"] == pytest.approx(1 / 3) and e["specificity"] == pytest.approx(1 / 2)
    assert e["balanced_accuracy"] == pytest.approx((1 / 3 + 1 / 2) / 2)
    assert e["in_scope_confusion_tp_fp_tn_fn"] == [1, 1, 0, 1]
    assert res["orbit_level"]["negative_controls_measured_yes"] == 1
    # "regular exactly when linearly stable": tp = 2, fn = 1, fp = 1, tn = 1
    assert res["orbit_level"]["linear_stability_alone"]["balanced_accuracy"] == pytest.approx((2 / 3 + 1 / 2) / 2)


def test_judge_numbers_are_reproduced():
    scores = json.loads((L.JUDGE / "scores.json").read_text())["labels"]["v2"]
    quoted = {"A": (0.845, 0.799), "D": (0.885, 0.738), "C2": (0.823, 0.885)}
    for name, dev in {"A": "opened", "D": "R3", "C2": "R4"}.items():
        o, s = L.stand_in(name, with_unstable=False)
        res = R.analyse(L.all_stable_as_scope(o), s, name, design=L.dev_design(name), n_boot=200, n_perm=20)
        c = res["candidates"]
        assert (round(c["rho_geo"]["near_accuracy"], 3), round(c["rho_S2"]["near_accuracy"], 3)) == quoted[name]
        for cand in ["rho_geo", "rho_S2", "rho_cov_c", "rho_self", "aLb"]:
            j = scores[cand]["sets"][dev]
            assert c[cand]["near_accuracy"] == pytest.approx(j["near_acc"], abs=1e-12)
            assert c[cand]["median_x"] == pytest.approx(j["median"], abs=1e-12)
            assert c[cand]["half_width_x"] == pytest.approx(j["half_width"], abs=1e-12)
            assert c[cand]["spearman_all"] == pytest.approx(j["spearman_all"], abs=1e-12)
        assert c["C0"]["near_accuracy"] == pytest.approx(scores["single_radius_refit_per_set"][dev]["near_acc"], abs=1e-12)
        assert res["rho50_check_against_table"]["consistent"]
        # the cap binds on no catalogue development orbit: P gives the numbers of rho_geo
        assert res["counts"]["cap_binds_in_scope"] == 0
        for k in ("near_accuracy", "median_x", "half_width_x"):
            assert c["PE"][k] == c["rho_geo"][k]


def test_analysis_is_deterministic_and_the_report_is_written(tmp_path):
    o, s = L.stand_in("C2")
    a = R.analyse(o, s, "C2", design=L.dev_design("C2"), n_boot=300, n_perm=50)
    b = R.analyse(o, s, "C2", design=L.dev_design("C2"), n_boot=300, n_perm=50)
    ja = json.dumps(a, default=R._jsonable, sort_keys=True)
    assert ja == json.dumps(b, default=R._jsonable, sort_keys=True)
    pj, pm = R.write_report(a, tmp_path, development=True)
    txt = pm.read_text()
    assert "DEVELOPMENT PHASE" in txt and "Verdict of the set" in txt
    assert json.loads(pj.read_text())["set"] == "C2"
    # a rehearsal marks every printed sentence; the result in memory and a report of the test phase do not carry the mark
    assert json.loads(pj.read_text())["verdict"]["sentence"].startswith(R.DEVELOPMENT_MARK) and R.DEVELOPMENT_MARK in txt
    assert not a["verdict"]["sentence"].startswith(R.DEVELOPMENT_MARK)
    pj2, pm2 = R.write_report(a, tmp_path / "test_phase")
    assert R.DEVELOPMENT_MARK not in pm2.read_text() and "DEVELOPMENT" not in pm2.read_text()
    for word in ["proves", "novel", "forever", "new discovery"]:
        assert word not in txt


def test_registered_design_thirteen_bars_and_the_wording_of_every_sentence():
    want = {"A": 3, "D": 3, "C2": 2, "L": 2, "H": 1, "U": 2}
    n = 0
    for name, d in R.REGISTERED.items():
        k = len(d["bars"]) + (1 if d.get("orbit_level_bar") else 0)
        assert k == want[name]
        n += k
        assert (d.get("orbit_level_bar") is not None) == (name == "A")
        assert sum(1 for b in d["bars"] if b["role"] == "level") == 1          # every set has exactly one bar on the size of the radius
        assert all(b["statistic"] == "abs_median_x_P" for b in d["bars"] if b["role"] == "level")
        for b in d["bars"]:
            assert b["statistic"] in ("diff_P_C0", "abs_median_x_P", "half_width_x_P", "ratio_half_width_x_P_to_radii") and b["role"] in ("level", "second")
        assert d["c3"] is not None and d["c3"] > 0
    assert n == 13
    # the bar added after the reviews: D3, a ratio that is 1 for every single radius
    d3 = R.REGISTERED["D"]["bars"][2]
    assert (d3["id"], d3["statistic"], d3["op"], d3["value"], d3["role"]) == ("D3", "ratio_half_width_x_P_to_radii", "<=", 0.80, "second")
    assert [b["value"] for b in R.REGISTERED["D"]["bars"][:2]] == [0.15, 0.14]          # D1 and D2 are unchanged
    assert [b["role"] for b in R.REGISTERED["H"]["bars"]] == ["level"]         # H tests the size of the radius only
    assert R.REGISTERED["U"]["level_only_outcome"] and not R.REGISTERED["L"].get("level_only_outcome")
    assert (R.PRIMARY, R.COMPARATOR, R.UNCAPPED, R.SINGLE, R.FIXED) == ("PE", "rho_S2", "rho_geo", "C0", "C3") and R.C_E == 1.41
    assert R.INTERVAL == (2.5, 97.5) and R.N_BOOT == 10000
    texts = dict(R.SENTENCES)
    texts.update({("conclusion", k): v for k, v in R.CONCLUSIONS.items()})
    texts[("qualifier",)] = R.QUALIFIER_LARGE_DISPLACEMENT
    texts.update({("clause", k): v for k, v in R.CLAUSES.items()})
    texts[("bands",)] = R.A_BANDS + R.A_BANDS_SHORT
    texts.update({("label", k): v for k, v in R.LABELS.items()})
    texts.update({("u", k): v for k, v in R.U_WORDS.items()})
    for name, d in R.REGISTERED.items():
        texts[("title", name)] = d["title"] + " " + d["kind"] + " " + " ".join(b["words"] for b in d["bars"])
    for key, text in texts.items():
        low = text.lower().replace("linearly stable", "linearly_s")
        for word in ["proves", "novel", "forever", "new discovery", " stable", "first"]:
            assert word not in low, (key, word)
    # every sentence of an informative verdict names the horizon, also when it is quoted alone
    for key in [k for k in R.SENTENCES if k[1] in ("met", "level only", "not met")]:
        assert "{N} periods" in R.SENTENCES[key], key
    # the sentences of set A say which margin bands the set does not hold
    for key in (("A", "met"), ("A", "not met"), ("A-orbit", "met"), ("A-orbit", "not met")):
        assert "margin bands next to the change of linear stability" in R.SENTENCES[key], key
    for k in ("all sets", "seen families only", "catalogue families only"):
        assert "margin bands next to the change of linear stability" in R.CONCLUSIONS[k]
    assert "holds on fresh orbits" not in R.CONCLUSIONS["seen families only"] and "met its registered bars on fresh orbits" in R.CONCLUSIONS["seen families only"]
    assert "{N} periods" in R.RULE_TEXT and all("{N}" in R.CONCLUSIONS[k] for k in ("all sets", "seen families only", "catalogue families only", "none"))


def test_uninformative_rules():
    rng = np.random.default_rng(1)
    shares, preds = {}, {}
    for i in range(30):
        shares[f"o{i:02d}"] = [1, 1, 0.75, 0.25, 0]
        preds[f"o{i:02d}"] = (2e-3 * 10 ** rng.normal(0, 0.05), 2e-3)
    o, s = toy(shares, preds)
    d = dict(R.REGISTERED["C2"], min_in_scope=40, min_class=5)
    res = R.analyse(o, s, "C2", design=d, n_boot=50, n_perm=20)
    assert res["verdict"]["set"] == "uninformative" and "fewer than 40" in res["informative"]["why_not"][0]
    # more than one third of the radii outside the ladder
    for i in range(12):
        shares[f"o{i:02d}"] = [1, 1, 1, 1, 1]
    o, s = toy(shares, preds)
    res = R.analyse(o, s, "C2", design=dict(d, min_in_scope=10), n_boot=50, n_perm=20)
    assert res["verdict"]["set"] == "uninformative" and "outside the ladder" in " ".join(res["informative"]["why_not"])
    # technical failures: four of 30 orbits lose a rung
    for i in range(12):
        shares[f"o{i:02d}"] = [1, 1, 0.75, 0.25, 0]
    o, s = toy(shares, preds)
    s = s[~(s["orbit"].isin(["o00", "o01", "o02", "o03"]) & (s["rho"] == 1e-2))]
    res = R.analyse(o, s, "C2", design=dict(d, min_in_scope=10), n_boot=50, n_perm=20)
    assert res["counts"]["technical_failures_in_scope"] == 4 and res["counts"]["in_scope_scored"] == 26
    assert res["verdict"]["set"] == "uninformative"
    # one failed orbit of 30 is left out and the set stays informative
    o, s = toy(shares, preds)
    s = s[~((s["orbit"] == "o00") & (s["rho"] == 1e-2))]
    res = R.analyse(o, s, "C2", design=dict(d, min_in_scope=10), n_boot=50, n_perm=20)
    assert res["informative"]["set"] and res["counts"]["in_scope_scored"] == 29


def test_bars_decide_the_verdict():
    rng = np.random.default_rng(4)
    shares, good, bad = {}, {}, {}
    for i in range(40):
        k = rng.integers(1, 4)                           # the fall sits after rung k
        sh = [1.0] * (k + 1) + [0.0] * (4 - k)
        sh[k] = 0.75
        if k + 1 < 5:
            sh[k + 1] = 0.25
        shares[f"o{i:02d}"] = sh
        r50 = math.sqrt(RUNGS[k] * RUNGS[k + 1]) if k + 1 < 5 else RUNGS[-1] * 3
        good[f"o{i:02d}"] = (r50 * 10 ** rng.normal(0, 0.03), r50)
        bad[f"o{i:02d}"] = (r50 * 10 ** 0.6, r50)                       # level wrong by 0.6 dex
    d = dict(R.REGISTERED["C2"], min_in_scope=10, min_class=5, reference_rho=1e-3, reported_rhos=[])
    o, s = toy(shares, good)
    res = R.analyse(o, s, "C2", design=d, n_boot=50, n_perm=20)
    assert res["verdict"]["set"] == "met" and all(b["met"] for b in res["bars"])
    assert res["verdict"]["sentence"].startswith("Transfer of the numbers to a catalogue family seen in development")
    o, s = toy(shares, bad)
    res = R.analyse(o, s, "C2", design=d, n_boot=50, n_perm=20)
    assert res["verdict"]["set"] == "not met" and res["bar_statistics"]["median_x_P"] == pytest.approx(-0.6, abs=1e-9)


def _horizon_tables(long_third_share, short_pred_factor, n=24, n_in=30):
    """n_in in-scope orbits whose P equals the measured radius (x = 0), and n short-horizon orbits
    with the same share curve at the main horizon (radius sqrt(3e-6)) and P = radius x
    short_pred_factor; at the long horizon the share of the third rung becomes long_third_share."""
    r = math.sqrt(3e-6)
    shares, long, preds, scope, short = {}, {}, {}, {}, []
    for i in range(n_in):
        shares[f"i{i:02d}"] = [1, 1, 0.75, 0.25, 0]
        preds[f"i{i:02d}"] = (r, 1e-3)
        scope[f"i{i:02d}"] = True
        short.append(False)
    for i in range(n):
        shares[f"h{i:02d}"] = [1, 1, 0.75, 0.25, 0]
        long[f"h{i:02d}"] = [1, 1, long_third_share, 0.25, 0]
        preds[f"h{i:02d}"] = (r * short_pred_factor, 1e-3)
        scope[f"h{i:02d}"] = False
        short.append(True)
    o, s = toy(shares, preds, scope=scope, extra_cols={"short_horizon_only": short})
    _, sl = toy(long, preds)
    return o, s, sl


def test_horizon_hypothesis_closer_not_closer_uninformative():
    """Secondary hypothesis: the median x of the short-horizon orbits is closer to the in-scope
    median x at the long horizon than at the main one. No deciding bar."""
    d = dict(R.REGISTERED["D"], min_in_scope=10, min_class=5, reference_rho=1e-3, reported_rhos=[])
    # the radius of the short-horizon orbits shrinks; P lies below it (x = +0.3): the median x moves towards the in-scope median 0
    o, s, sl = _horizon_tables(0.5625, 10 ** -0.3)
    h = R.analyse(o, s, "D", shares_long=sl, design=d, n_boot=100, n_perm=20)["horizon"]
    e = h["by_candidate"][R.PRIMARY]
    assert e["n_scored"] == 24 and e["orbits_smaller_equal_larger"] == [24, 0, 0]
    assert e["median_x_in_scope_main"] == pytest.approx(0.0, abs=1e-12) and e["median_x_short_main"] == pytest.approx(0.3, abs=1e-9)
    assert e["distance_long"] < e["distance_main"] and h["verdict"] == "closer"
    assert "closer to the in-scope median x at 8,000 periods than at 2,000" in h["sentence"] and "no deciding bar" in h["sentence"]
    # P lies above the radius (x = -0.3): shrinking moves the median x away
    o, s, sl = _horizon_tables(0.5625, 10 ** 0.3)
    h = R.analyse(o, s, "D", shares_long=sl, design=d, n_boot=100, n_perm=20)["horizon"]
    assert h["verdict"] == "not closer" and h["by_candidate"][R.PRIMARY]["distance_long"] > h["by_candidate"][R.PRIMARY]["distance_main"]
    # no change at all: a tie is "not closer"
    o, s, sl = _horizon_tables(0.75, 10 ** -0.3)
    h = R.analyse(o, s, "D", shares_long=sl, design=d, n_boot=100, n_perm=20)["horizon"]
    assert h["verdict"] == "not closer" and h["by_candidate"][R.PRIMARY]["orbits_smaller_equal_larger"] == [0, 24, 0]
    # fewer than 20 scored short-horizon orbits: uninformative
    o, s, sl = _horizon_tables(0.5625, 10 ** -0.3, n=12)
    res = R.analyse(o, s, "D", shares_long=sl, design=d, n_boot=100, n_perm=20)
    assert res["horizon"]["verdict"] == "uninformative"
    # the hypothesis never enters the verdict of the set: the bars and the verdict are those of the run without a long table
    res0 = R.analyse(o, s, "D", design=d, n_boot=50, n_perm=20)
    assert res["verdict"]["set"] == res0["verdict"]["set"] and [b["met"] for b in res["bars"]] == [b["met"] for b in res0["bars"]]
    assert [b["met"] for b in res["bars"][:2]] == [True, True]
    # without a long table the hypothesis is uninformative and says why
    assert res0["horizon"]["verdict"] == "uninformative"
    # the sentence carries the share of the distance that closed
    o, s, sl = _horizon_tables(0.5625, 10 ** -0.3)
    h = R.analyse(o, s, "D", shares_long=sl, design=d, n_boot=100, n_perm=20)["horizon"]
    e = h["by_candidate"][R.PRIMARY]
    assert e["share_of_the_distance_closed"] == pytest.approx((e["distance_main"] - e["distance_long"]) / e["distance_main"])
    assert "share of the distance at 2,000 periods that closed" in h["sentence"]


def test_adapter_for_the_tables_of_the_pipeline():
    table = pd.DataFrame({"orbit_id": ["a", "b", "c"], "set": "X", "verdict": ["stable", "stable", "unstable"],
                          "linearly_stable": [1, 1, 0], "in_scope": [1, 0, 0], "out_of_scope_only_turns": [0, 1, 0],
                          "m1": [1.0, 1.1, 1.2], "m2": [1.0, 0.9, 0.8], "PE": [2e-3, 2e-3, 0.0], "rho_geo": [2e-3, 2e-3, 0.0], "rho_S2": [1e-3, 1e-3, 0.0],
                          "X_band": ["4 to 5.5", "[5.5, 7)", ""], "large_displacement": [1, 0, ""], "beta_band": ["", "", ""],
                          "rho50_v2_final": [1.7e-3, 1.7e-3, 3.3e-5], "rho50_code_v2_final": [0, 0, -1], "complete": [1, 1, 1]})
    rows = []
    for oid, sh in [("a", [32, 32, 24, 8, 0]), ("b", [32, 32, 24, 8, 0]), ("c", [0, 0, 0, 0, 0])]:
        for j, (r, k) in enumerate(zip(RUNGS, sh)):
            rows.append({"set": "X", "orbit_id": oid, "which": "final", "horizon": 2000, "rho": r, "rho_index": j, "n": 32, "n_regular_v2": k, "n_regular_off": k})
            rows.append({"set": "X", "orbit_id": oid, "which": "half", "horizon": 1000, "rho": r, "rho_index": j, "n": 32, "n_regular_v2": 32, "n_regular_off": 32})
        if oid == "b":
            for j, (r, k) in enumerate(zip(RUNGS, sh)):
                rows.append({"set": "X", "orbit_id": oid, "which": "long", "horizon": 8000, "rho": r, "rho_index": j, "n": 32, "n_regular_v2": k, "n_regular_off": k})
    o, s, sl = R.from_pipeline(table, pd.DataFrame(rows))
    assert list(o["verdict"]) == ["linearly stable", "linearly stable", "linearly unstable"]
    assert list(o["in_scope"]) == [True, False, False] and list(o["short_horizon_only"]) == [False, True, False]
    assert len(s) == 15 and len(sl) == 5 and set(s.columns) == {"orbit", "rho", "n", "n_regular"}
    o2, s2 = R.normalise_tables(o, s)
    assert o2["orbit"].tolist() == ["a", "b", "c"] and o2["rho50"].iloc[0] == pytest.approx(1.7e-3)
    # the strata written with the predictions pass through unchanged and are read in one spelling
    assert R.stratum_labels(o2, "X_band", R.REGISTERED["U"]["strata"]["X_band"]) == ["4 to 5.5", "5.5 to 7", None]
    assert R.stratum_labels(o2, "large_displacement", {}) == ["yes", "no", None]
    assert R.stratum_labels(o2, "beta_band", R.REGISTERED["L"]["strata"]["beta_band"]) == [None, None, None]


def test_stand_ins_hold_no_test_orbit_and_the_scope_counts():
    m = L.master()                                   # asserts that no development orbit is a test candidate
    assert len(m) == 441
    got = {s: int(g.in_scope.sum()) for s, g in m.groupby("set")}
    assert got["opened"] == 117 and got["R3"] == 26 and got["R4"] == 42
    assert int(m[m.set == "R3"].short_horizon_only.sum()) == 17
    o, s = L.stand_in("A")
    assert len(o) == 417 and int((~o.linearly_stable).sum()) == 276 and not o[~o.linearly_stable].in_scope.any()


def test_guard_against_unsealing_is_in_the_source():
    """The variable RFI_UNSEAL_LOCKBOX is never set by this campaign's round 3, also not in a
    test. So the guard is checked in the source text: both files stop before any other work when
    the variable is set, and neither assigns it."""
    for f in (ROOT / "experiments" / "110_round3_test" / "r3_analyse.py", HERE / "st_lib.py"):
        src = f.read_text()
        assert 'if os.environ.get("RFI_UNSEAL_LOCKBOX"):\n    raise SystemExit("REFUSED' in src
        assert 'environ["RFI_UNSEAL_LOCKBOX"]' not in src and "RFI_UNSEAL_LOCKBOX=" not in src
    import os
    assert not os.environ.get("RFI_UNSEAL_LOCKBOX")


def test_a_bar_on_x_is_not_met_when_p_leaves_out_too_many_orbits():
    shares, preds = {}, {}
    for i in range(40):
        shares[f"o{i:02d}"] = [1, 1, 0.75, 0.25, 0]
        preds[f"o{i:02d}"] = (math.sqrt(3e-6), 1e-3)
    for i in range(4):                                   # 10 % of the orbits: P abstains
        preds[f"o{i:02d}"] = (float("nan"), 1e-3)
    o, s = toy(shares, preds)
    d = dict(R.REGISTERED["D"], min_in_scope=10, min_class=5, reference_rho=1e-3, reported_rhos=[], horizon=None)
    res = R.analyse(o, s, "D", design=d, n_boot=50, n_perm=20)
    assert res["bar_statistics"]["abs_median_x_P"] == pytest.approx(0.0, abs=1e-12)     # the x that exist are perfect
    assert [b["met"] for b in res["bars"]] == [False, False, False] and "no finite radius" in res["bars"][0]["note"]
    assert res["verdict"]["set"] == "not met"
    assert res["candidates"][R.PRIMARY]["near_accuracy"] == pytest.approx(0.9)          # the four abstentions count as wrong
    for i in range(4):
        preds[f"o{i:02d}"] = (math.sqrt(3e-6), 1e-3)
    preds["o00"] = (float("nan"), 1e-3)                  # 2.5 %: allowed
    o, s = toy(shares, preds)
    res = R.analyse(o, s, "D", design=d, n_boot=50, n_perm=20)
    assert [b["met"] for b in res["bars"][:2]] == [True, True]
    # a prediction that failed in stage 1 on a candidate not found linearly unstable counts with the orbits
    # without a finite radius: 1 abstention + 2 failed of 40 + 2 is above 5 %
    res = R.analyse(o, s, "D", design=d, n_boot=50, n_perm=20,
                    selection_counts={"for_the_sentences": {"predictions_failed_on_a_candidate_not_found_linearly_unstable": 2}})
    assert res["informative"]["share_in_scope_without_a_finite_radius_of_P"] == pytest.approx(3 / 42)
    assert [b["met"] for b in res["bars"][:2]] == [False, False]


def _spread_tables(rng, n=40, noise=0.03, single=None):
    """n orbits whose radii span more than a decade; P = radius x 10^N(0, noise), or one radius for all."""
    shares, preds = {}, {}
    for i in range(n):
        k = int(rng.integers(0, 4))
        sh = [1.0] * (k + 1) + [0.0] * (4 - k)
        sh[k], sh[k + 1] = 0.75, 0.25
        shares[f"o{i:02d}"] = sh
        r50 = math.sqrt(RUNGS[k] * RUNGS[k + 1])
        preds[f"o{i:02d}"] = (single if single is not None else r50 * 10 ** rng.normal(0, noise), r50)
    return toy(shares, preds)


def test_bar_D3_cannot_be_met_by_one_radius_and_is_met_by_a_radius_that_follows_the_orbits():
    """Bar D3 (added after the reviews): half width of x of P at most 0.80 times the half width of
    log10 rho_50 of the same orbits. For ANY single radius the ratio is exactly 1."""
    d = dict(R.REGISTERED["D"], min_in_scope=10, min_class=5, reference_rho=1e-3, reported_rhos=[], horizon=None, strata={})
    o, s = _spread_tables(np.random.default_rng(11))
    res = R.analyse(o, s, "D", design=d, n_boot=50, n_perm=20)
    st = res["bar_statistics"]
    assert st["ratio_half_width_x_P_to_radii"] == pytest.approx(st["half_width_x_P"] / st["half_width_log10_rho50_same_orbits"])
    assert st["ratio_half_width_x_P_to_radii"] < 0.3 and res["bars"][2]["id"] == "D3" and res["bars"][2]["met"] is True
    assert res["verdict"]["set"] == "met" and "met its three registered bars over" in res["verdict"]["sentence"]
    for radius in (1e-4, 7e-4, 2e-3, 0.5):
        o1, s1 = _spread_tables(np.random.default_rng(11), single=radius)
        r1 = R.analyse(o1, s1, "D", design=d, n_boot=50, n_perm=20)
        assert r1["bar_statistics"]["ratio_half_width_x_P_to_radii"] == pytest.approx(1.0, abs=1e-12)
        assert r1["bars"][2]["met"] is False and r1["verdict"]["set"] == "not met"
    # the weights path gives the same ratio (the simulations of experiment 112 use it)
    o2, s2 = R.normalise_tables(o, s)
    rungs, share, _ = R.share_matrix(o2["orbit"].tolist(), s2)
    E = R.Engine(rungs, share)
    S = R.Scorer(E, {R.PRIMARY: o2["PE"].to_numpy(float), R.COMPARATOR: o2["rho_S2"].to_numpy(float)}, np.ones(E.n_orb, bool))
    W = np.random.default_rng(3).integers(0, 3, size=(5, E.n_orb)).astype(float)
    got = S.bar_statistics(W)["ratio_half_width_x_P_to_radii"]
    for b in range(5):
        idx = np.repeat(np.arange(E.n_orb), W[b].astype(int))
        x = S.xs[R.PRIMARY][idx]
        lr = np.log10(E.rho50[idx])
        want = ((np.percentile(x, 84) - np.percentile(x, 16)) / 2) / ((np.percentile(lr, 84) - np.percentile(lr, 16)) / 2)
        assert got[b] == pytest.approx(want, rel=1e-9)
    # all radii equal: the ratio has no value and the bar counts as not met
    shares = {f"o{i:02d}": [1, 1, 0.75, 0.25, 0] for i in range(30)}
    o3, s3 = toy(shares, {k: (math.sqrt(3e-6), 1e-3) for k in shares})
    r3 = R.analyse(o3, s3, "D", design=d, n_boot=50, n_perm=20)
    assert r3["bars"][2]["met"] is None and r3["verdict"]["set"] == "not met"


def test_clauses_of_the_sentences_and_the_blocks_reported_with_no_bar():
    rng = np.random.default_rng(5)
    o, s = _spread_tables(rng, n=40)
    n = len(o)
    o["C3"] = 7e-4
    o["NN"] = o["rho_S2"].to_numpy() * 10 ** rng.normal(0, 0.1, n)
    o["NN_grid_steps"] = np.arange(n) % 21
    o["NN_band"] = np.where(o["NN_grid_steps"] > 10, R.NN_FAR, R.NN_NEAR)
    o["P_infinite"] = 0
    o["twist_shifted_start"] = [1, 1] + [0] * (n - 2)
    o["E_perp_report_apart"] = 0
    o["smallest_mismatch_A_other_K"] = 0.5
    d = dict(R.REGISTERED["D"], min_in_scope=10, min_class=5, reference_rho=1e-3, reported_rhos=[], horizon=None)
    counts = {"n_candidates": 60, "n_walked": 55, "walked_by_group": {"in_scope": 40, "short_horizon": 9, "out_of_scope_other": 2},
              "for_the_sentences": {"linearly_stable_candidates_examined": 51, "of_them_out_of_scope": 11, "of_them_out_of_scope_and_measured": 0,
                                    "predictions_failed_on_a_candidate_not_found_linearly_unstable": 0}}
    res = R.analyse(o, s, "D", design=d, n_boot=50, n_perm=20, horizon_periods=2000, selection_counts=counts)
    t = res["verdict"]["sentence"]
    assert "over 2,000 periods" in t
    assert "Of the 51 linearly stable candidates examined, 11 were out of scope; the rule makes no statement about them." in t
    assert "Of the 40 in-scope radii, 0 lay outside the ladder" in t
    assert "One radius fixed from development data before the freeze (0.0007)" in t and "No single radius can meet bar D3." in t
    assert "the measured radius of the nearest development orbit of the reference table of comparator NN" in t and "more than 10 grid steps from every orbit of that table" in t
    nd = res["nearest_development_orbit"]
    assert nd["in_scope_orbits_more_than_10_grid_steps_away"] == int((o["NN_grid_steps"] > 10).sum())
    assert nd["near_accuracy_NN"] == pytest.approx(res["candidates"]["NN"]["near_accuracy"])
    assert "P_minus_NN" in res["paired"] and "NN_band" in res["strata"] and set(res["strata"]["NN_band"]["levels"]) == {R.NN_NEAR, R.NN_FAR}
    # orbits listed apart stay in the deciding statistics; the bars without them are shown beside
    fl = res["reported_apart_flags"]
    assert fl["twist_shifted_start"]["in_scope_scored"] == 2 and fl["twist_shifted_start"]["orbit_ids"] == ["o00", "o01"]
    assert set(fl["twist_shifted_start"]["bars_without_them"]) == {"D1", "D2", "D3"}
    assert fl["P_infinite"]["in_scope_scored"] == 0 and "bars_without_them" not in fl["P_infinite"]
    assert fl["verdict_equals_stored"]["column_in_the_table"] is False and fl["K_threshold_margin"]["smallest"] == 0.5
    assert res["counts"]["in_scope_scored"] == 40
    # every orbit weighted alike
    ow = res["orbit_weighted_near_pairs"]
    S_k = res["candidates"][R.PRIMARY]["near_accuracy"]
    assert 0 <= ow["share"][R.PRIMARY] <= 1 and ow["pooled_P_minus_C0"] == pytest.approx(S_k - res["candidates"]["C0"]["near_accuracy"])
    md = R.to_markdown(res)
    for head in ("Every orbit weighted alike", "The nearest measured development orbit as a prediction", "Orbits listed apart", "Counts of stage 1"):
        assert head in md, head
    # an uninformative set carries no clause
    r_un = R.analyse(o, s, "D", design=dict(d, min_in_scope=1000), n_boot=50, n_perm=20, selection_counts=counts)
    assert r_un["verdict"]["set"] == "uninformative" and "linearly stable candidates examined" not in r_un["verdict"]["sentence"]


def test_power_law_in_X_and_one_radius_per_band_are_reported_for_H_and_U():
    rng = np.random.default_rng(8)
    shares, preds, X = {}, {}, []
    for i in range(40):
        k = i % 4
        sh = [1.0] * (k + 1) + [0.0] * (4 - k)
        sh[k], sh[k + 1] = 0.75, 0.25
        shares[f"o{i:02d}"] = sh
        r50 = math.sqrt(RUNGS[k] * RUNGS[k + 1])
        preds[f"o{i:02d}"] = (2e-3, r50)                 # P is one number: it cannot follow the orbits
        X.append([1.2, 2.0, 3.0, 6.0][k] * 10 ** rng.normal(0, 0.01))
    o, s = toy(shares, preds, extra_cols={"X": X})
    d = dict(R.REGISTERED["H"], min_in_scope=10, min_class=5, reference_rho=1e-3, reported_rhos=[])
    res = R.analyse(o, s, "H", design=d, n_boot=50, n_perm=20, horizon_periods=2000)
    xl = res["x_law"]
    assert xl["log10_rho50_equals_a_plus_b_log10_X"]["b"] > 1.0 and xl["log10_rho50_equals_a_plus_b_log10_X"]["orbits_fitted"] == 40
    assert xl["near_accuracy_one_radius_per_band"] == pytest.approx(1.0)        # the radius is a function of the band here
    assert xl["near_accuracy_power_law_in_X"] > xl["near_accuracy_P"] and xl["near_accuracy_C0"] == pytest.approx(res["candidates"]["C0"]["near_accuracy"])
    assert "a power law in the period ratio X (two numbers) was right on" in res["verdict"]["sentence"]
    assert "Rules that know the period ratio X" in R.to_markdown(res)
    assert "x_law" not in R.analyse(o, s, "C2", design=dict(R.REGISTERED["C2"], min_in_scope=10, min_class=5, reference_rho=1e-3, reported_rhos=[]), n_boot=50, n_perm=20)


def test_planned_neighbours_and_the_technical_failure_rule():
    """An orbit fails technically when a planned neighbour has no result (section 7.7)."""
    shares = {f"o{i:02d}": [1, 1, 0.75, 0.25, 0] for i in range(30)}
    preds = {k: (math.sqrt(3e-6), 1e-3) for k in shares}
    o, s = toy(shares, preds)
    d = dict(R.REGISTERED["C2"], min_in_scope=10, min_class=5, reference_rho=1e-3, reported_rhos=[])
    assert R.MIN_NEIGHBOURS_SHARE == 1.0 and R.NEIGHBOURS_PER_RUNG == 32
    s1 = s.copy()
    s1.loc[(s1["orbit"] == "o03") & (s1["rho"] == 1e-3), "n"] = 31          # one neighbour of one rung is missing
    s1.loc[(s1["orbit"] == "o03") & (s1["rho"] == 1e-3), "n_regular"] = 23
    res = R.analyse(o, s1, "C2", design=d, n_boot=50, n_perm=20, planned_neighbours=32)
    assert res["counts"]["technical_failure_ids"] == ["o03"] and res["counts"]["in_scope_scored"] == 29
    # the registered number comes from the config, not from the largest count in the table
    s2 = s.copy()
    s2["n"], s2["n_regular"] = 16, (s2["n_regular"] // 2)
    res = R.analyse(o, s2, "C2", design=d, n_boot=50, n_perm=20, planned_neighbours=32)
    assert res["counts"]["technical_failures_all"] == 30 and res["verdict"]["set"] == "uninformative"


def test_a_set_without_any_complete_orbit_is_uninformative(tmp_path):
    o, s = toy({"a": [1, 1, 0.75, 0.25, 0], "b": [1, 1, 0.75, 0.25, 0]}, {"a": (2e-3, 1e-3), "b": (2e-3, 1e-3)})
    s = s[s["rho"] < 5e-3]                                  # "a" keeps a hole below
    s = s[~((s["orbit"] == "a") & (s["rho"] == 1e-3)) & ~((s["orbit"] == "b") & (s["rho"] == 3e-4))]
    res = R.analyse(o, s, "C2", n_boot=20, n_perm=5)
    assert res["verdict"]["set"] == "uninformative" and res["counts"]["in_scope_scored"] == 0
    pj, pm = R.write_report(res, tmp_path)
    assert "uninformative" in pm.read_text()


# ------------------------------------------------------------------------------------------------
# second pass of 26 December 2026: primary PE, comparators C2 and C3, sets L, H and U
# ------------------------------------------------------------------------------------------------
def _fall_tables(n=40, seed=4, level=0.0, same_radius=False, noise=0.03, k_high=4):
    """n in-scope orbits on RUNGS whose fall sits after rung 1, 2 or 3 (radii over about one
    decade; k_high = 3: after rung 1 or 2 only, so that the top rung holds no regular neighbour),
    or all after rung 2 (same_radius). P = radius x 10^level x noise; rho_S2 = radius."""
    rng = np.random.default_rng(seed)
    shares, preds = {}, {}
    for i in range(n):
        k = 2 if same_radius else int(rng.integers(1, k_high))
        sh = [1.0] * (k + 1) + [0.0] * (4 - k)
        sh[k], sh[k + 1] = 0.75, 0.25
        shares[f"o{i:02d}"] = sh
        r50 = math.sqrt(RUNGS[k] * RUNGS[k + 1])
        preds[f"o{i:02d}"] = (r50 * 10 ** (level + rng.normal(0, noise)), r50)
    return shares, preds


def _u_design(**changes):
    d = dict(R.REGISTERED["U"], min_in_scope=10, min_class=5, min_inside_ladder=10, top_rung_rule=None, second_measurement=None)
    d.update(changes)
    return d


def test_primary_column_is_read_or_computed_and_checked():
    o = pd.DataFrame({"orbit": list("abcdef"), "rho_geo": [2e-3, 2e-3, float("inf"), float("nan"), 2e-3, 2e-3],
                      "E_perp": [141.0, 1410.0, 1410.0, 141.0, float("nan"), 0.0]})
    got, info = R.with_primary(o)
    # min(rho_geo, 1.41 / E_perp); an infinite rho_geo gives the cap; an undefined input gives no value (abstention)
    want = [2e-3, 1e-3, 1e-3, np.nan, np.nan, np.nan]
    assert np.allclose(got["PE"].to_numpy(), want, equal_nan=True, rtol=1e-14) and "computed here" in info["source"]
    # a supplied column is used as it is, and compared with the rule
    o2 = o.assign(PE=[2e-3, 1e-3, 1e-3, np.nan, np.nan, np.nan])
    got2, info2 = R.with_primary(o2)
    assert info2["source"].startswith("column PE") and info2["check_against_min_of_rho_geo_and_cap"]["orbits_that_differ_by_more_than_1e-9"] == 0
    assert info2["check_against_min_of_rho_geo_and_cap"]["orbits_compared"] == 3
    o3 = o.assign(PE=[2e-3, 2e-3, 1e-3, np.nan, np.nan, np.nan])          # the second orbit ignores the cap
    assert R.with_primary(o3)[1]["check_against_min_of_rho_geo_and_cap"]["orbits_that_differ_by_more_than_1e-9"] == 1
    # an alias of the column name is accepted; a table with neither the column nor its inputs is refused
    assert "PE" in R.with_primary(pd.DataFrame({"orbit": ["a"], "rho_PE": [1e-3], "rho_geo": [2e-3]}))[0].columns
    with pytest.raises(KeyError):
        R.with_primary(pd.DataFrame({"orbit": ["a"], "rho_geo": [2e-3]}))


def test_the_cap_rule_here_equals_the_function_of_experiment_118():
    """r3_analyse._capped re-states `capped` of experiments/118_cap_judge/final_candidates.py
    (imported read-only, no bytecode written). The two must agree on every kind of input."""
    sys.path.insert(0, str(ROOT / "experiments" / "118_cap_judge"))
    try:
        import final_candidates as FC
    finally:
        sys.path.pop(0)
    assert FC.C_E == R.C_E
    vals = [0.0, 1e-6, 3e-3, 0.5, float("inf"), float("nan"), -1.0]
    caps = [1e-6, 2e-3, 0.7, float("nan"), 0.0, -2.0, float("inf")]
    for r in vals:
        for c in caps:
            a, b = float(R._capped(r, c)), FC.capped(r, c)
            assert (math.isnan(a) and math.isnan(b)) or a == b, (r, c, a, b)
    for e in [141.0, 0.0, float("nan"), -3.0, 1e-9]:
        o = pd.DataFrame({"orbit": ["a"], "rho_geo": [0.02], "E_perp": [e]})
        a, b = float(R.with_primary(o)[0]["PE"].iloc[0]), FC.primary(0.02, e, 1.0, which="PE")
        assert (math.isnan(a) and math.isnan(b)) or a == pytest.approx(b, rel=1e-15), (e, a, b)


def test_the_seven_development_sets_of_experiment_118_are_reproduced():
    """Median x, half width and near pairs right of P = PE, comparator C2 = rho_geo, C1 = rho_S2,
    C0 and PN on the seven development sets of results/118_cap_judge/table.md (numbers: rule.json)."""
    import st02_reproduce as S2
    rule = json.loads((L.R118 / "rule.json").read_text())["table"]
    shares = []
    for name in ["opened", "R4", "pilot2", "R3", "R2b", "lagrange_scoring", "hier114"]:
        o, s, dkey, d = S2.judge118_set(name)
        res = R.analyse(o, s, dkey, design=d, n_boot=50, n_perm=10)
        c = res["candidates"]
        assert res["counts"]["in_scope_scored"] == rule[name]["PE"]["orbits"] and res["counts"]["near_pairs_in_scope"] == rule[name]["PE"]["near_pairs"]
        for cand in ["PE", "rho_geo", "rho_S2", "C0", "PN"]:
            j = rule[name][cand]
            assert c[cand]["median_x"] == pytest.approx(j["median_x"], abs=1e-12)
            assert c[cand]["half_width_x"] == pytest.approx(j["half_width"], abs=1e-12)
            assert c[cand]["near_right"] == j["near_right"] and c[cand]["near_accuracy"] == pytest.approx(j["share_right"], abs=1e-12)
        assert c["C0"]["cut"] == pytest.approx(rule[name]["C0"]["radius"], rel=1e-12)
        assert res["counts"]["cap_binds_in_scope"] == rule[name]["PE"]["cap_binds"]
        shares.append(c["PE"]["near_accuracy"])
    assert round(float(np.mean(shares)), 3) == 0.820          # mean of the seven shares in table.md


def test_fixed_radius_and_strata_expectations_equal_the_computed_files():
    """C3 and the values expected in advance are registered in the script; st01_standins.py
    computes them from development orbits and writes them to results/112_round3_stats/."""
    c3 = json.loads((L.OUT / "c3_check.json").read_text())["sets"]
    pipe = json.loads((ROOT / "results" / "110_round3_test" / "sets" / "C3_radii.json").read_text())["radii"]
    for name, d in R.REGISTERED.items():
        # the number in the script, the file from which the pipeline fills the column C3, and the recomputation of experiment 112
        assert d["c3"] == float(pipe[name]["C3"]) and d["c3"] == pytest.approx(c3[name]["median_rho50"], rel=1e-12), name
    se = json.loads((L.OUT / "strata_expected.json").read_text())["sets"]
    n = 0
    for name in ("L", "H", "U"):
        for col, spec in R.REGISTERED[name]["strata"].items():
            for lev, ex in spec["expected"].items():
                assert round(se[name][col][lev]["median_x"], 2) == ex["median_x"] and se[name][col][lev]["development_orbits"] == ex["development_orbits"]
                n += 1
    assert n == 2 + 6 + 6
    assert R.REGISTERED["H"]["strata"]["X_band"]["edges"] == [1.0, 1.5, 2.5, 4.0, 8.0] and R.REGISTERED["U"]["strata"]["X_band"]["edges"] == [3.0, 4.0, 5.5, 7.0, 9.0]
    assert R.REGISTERED["L"]["strata"]["beta_band"]["edges"] == [0.08, 0.12]


def test_band_and_flag_labels():
    assert R.band_key("1 to 1.5") == R.band_key("[1, 1.5)") == R.band_key("1-1.5") == R.band_key("X 1.0 to 1.50") == "1 to 1.5"
    assert R.band_key("") is None and R.band_key(float("nan")) is None and R.band_key("rest") == "rest"
    assert [R.flag_key(v) for v in (1, 1.0, True, "yes", 0, "0", False, "no", "", None, float("nan"))] == ["yes"] * 4 + ["no"] * 4 + [None] * 3
    o = pd.DataFrame({"X": [3.0, 3.99, 4.0, 6.9, 9.0, 2.0, np.nan], "beta": [0.08, 0.1, 0.12, 0.13, 0.5, 0.07, np.nan]})
    # without the column the band is formed from X or beta with the registered edges
    assert R.stratum_labels(o, "X_band", R.REGISTERED["U"]["strata"]["X_band"]) == ["3 to 4", "3 to 4", "4 to 5.5", "5.5 to 7", "7 to 9", "outside the registered bands", None]
    assert R.stratum_labels(o, "beta_band", R.REGISTERED["L"]["strata"]["beta_band"]) == ["0.08 to 0.12"] * 3 + ["rest"] * 3 + [None]
    o["beta_band"] = ["0.08 to 0.12", "0.08-0.12", "rest", "other", "0.12 to 1.3", "", None]
    assert R.stratum_labels(o, "beta_band", R.REGISTERED["L"]["strata"]["beta_band"]) == ["0.08 to 0.12"] * 2 + ["rest"] * 3 + [None, None]


def test_set_U_met_level_only_not_met():
    # radii spread over a decade and P right: both bars met
    sh, pr = _fall_tables()
    o, s = toy(sh, pr)
    res = R.analyse(o, s, "U", design=_u_design(), n_boot=50, n_perm=20)
    assert res["verdict"]["set"] == "met" and res["bar_statistics"]["spread_log10_rho50"] >= 0.5
    assert res["verdict"]["sentence"].startswith("Family not seen in development") and "two branches of one construction" in res["verdict"]["sentence"]
    assert "One radius fixed from development data before the freeze (0.015058)" in res["verdict"]["sentence"]
    assert res["orbit_level"]["reference_chosen_from_the_outcomes"] is True and "bar" not in res["orbit_level"]
    # every radius the same: the size is right, but telling orbits apart cannot be tested
    sh, pr = _fall_tables(same_radius=True)
    o, s = toy(sh, pr)
    res = R.analyse(o, s, "U", design=_u_design(), n_boot=50, n_perm=20)
    b = {x["id"]: x for x in res["bars"]}
    assert res["verdict"]["set"] == "level only" and b["U1"]["met"] is True and b["U2"]["met"] is False and b["U2"]["testable"] is False
    assert "only" in res["verdict"]["sentence"] or "was not shown" in res["verdict"]["sentence"]
    # radii spread, size right, but P no better than one radius (P = one number for all): level only
    sh, pr = _fall_tables()
    med = float(np.median([v[1] for v in pr.values()]))
    o, s = toy(sh, {k: (med, v[1]) for k, v in pr.items()})
    res = R.analyse(o, s, "U", design=_u_design(), n_boot=50, n_perm=20)
    assert res["verdict"]["set"] == "level only" and res["bar_statistics"]["diff_P_C0"] <= 0
    # P too generous by a factor 10^0.4: the size is wrong, whatever the second bar says
    sh, pr = _fall_tables(level=0.4)
    o, s = toy(sh, pr)
    res = R.analyse(o, s, "U", design=_u_design(), n_boot=50, n_perm=20)
    assert res["verdict"]["set"] == "not met" and res["bar_statistics"]["median_x_P"] == pytest.approx(-0.4, abs=0.02)
    assert "too generous by a factor 2." in res["verdict"]["sentence"] and "did not transfer" in res["verdict"]["sentence"]
    # a factor 1.7 too generous (the overshoot known from hier114 at large X) stays inside the bar of 0.30
    sh, pr = _fall_tables(level=math.log10(1.7), noise=0.0)
    o, s = toy(sh, pr)
    res = R.analyse(o, s, "U", design=_u_design(), n_boot=50, n_perm=20)
    assert {x["id"]: x["met"] for x in res["bars"]}["U1"] is True and res["bar_statistics"]["median_x_P"] == pytest.approx(-0.2304, abs=1e-3)
    # only set U has the outcome "level only": the same tables under the design of set L are "not met"
    sh, pr = _fall_tables(same_radius=True)
    o, s = toy(sh, pr)
    res = R.analyse(o, s, "L", design=dict(R.REGISTERED["L"], min_in_scope=10, min_class=5), n_boot=50, n_perm=20)
    assert res["verdict"]["set"] == "not met"
    # set H has the size bar alone
    res = R.analyse(o, s, "H", design=dict(R.REGISTERED["H"], min_in_scope=10, min_class=5), n_boot=50, n_perm=20)
    assert res["verdict"]["set"] == "met" and "size of the radius along the period ratio X only" in res["verdict"]["sentence"]
    # the reference distance 0.133 of set H is not a rung of this toy ladder: the reading is left out, nothing stops
    assert "0.133 is not a rung" in res["orbit_level_not_made"] and "orbit_level" not in res
    # for set A, whose orbit-level outcome carries a bar, that bar is then uninformative
    res = R.analyse(o, s, "A", design=dict(R.REGISTERED["A"], min_in_scope=10, min_class=5, reference_rho=0.5, reported_rhos=[]), n_boot=50, n_perm=20)
    assert res["orbit_level_not_made_verdict"]["verdict"] == "uninformative" and "Not made" in R.to_markdown(res)


def test_set_U_uninformative_rules():
    sh, pr = _fall_tables()
    o, s = toy(sh, pr)
    # the registered design asks for the second measurement: without it the set is uninformative
    res = R.analyse(o, s, "U", design=_u_design(second_measurement=R.REGISTERED["U"]["second_measurement"]), n_boot=50, n_perm=20)
    assert res["verdict"]["set"] == "uninformative" and "second measurement" in " ".join(res["informative"]["why_not"])
    # a second measurement on 10 orbits, rungs around the fall, no change: passed
    ids = list(sh)[:10]
    long = s[s["orbit"].isin(ids) & (s["rho"] >= 3e-4)].copy()
    res = R.analyse(o, s, "U", shares_long=long, design=_u_design(second_measurement=R.REGISTERED["U"]["second_measurement"]), n_boot=50, n_perm=20)
    assert res["second_measurement"]["passed"] and res["second_measurement"]["orbits_scored"] == 10 and res["second_measurement"]["median_change_log10_rho50"] == 0.0
    assert res["verdict"]["set"] == "met"
    # the radius of every re-measured orbit falls by about 0.16 decades: not passed, the set is uninformative
    worse = long.copy()
    worse.loc[worse["n_regular"] == 24, "n_regular"] = 18          # the share 0.75 becomes 0.5625
    res = R.analyse(o, s, "U", shares_long=worse, design=_u_design(second_measurement=R.REGISTERED["U"]["second_measurement"]), n_boot=50, n_perm=20)
    assert not res["second_measurement"]["passed"] and res["second_measurement"]["median_change_log10_rho50"] < -0.1 and res["verdict"]["set"] == "uninformative"
    # fewer than 8 orbits with a change: not passed
    res = R.analyse(o, s, "U", shares_long=long[long["orbit"].isin(ids[:5])], design=_u_design(second_measurement=R.REGISTERED["U"]["second_measurement"]), n_boot=50, n_perm=20)
    assert not res["second_measurement"]["passed"] and "fewer than 8" in res["second_measurement"]["why"]
    # top rung: more than a tenth of the orbits keep a share above 0.1 there
    sh, pr = _fall_tables(k_high=3)
    sh2 = {k: (v[:4] + [0.25] if i < 6 else v) for i, (k, v) in enumerate(sh.items())}
    o2, s2 = toy(sh2, pr)
    res = R.analyse(o2, s2, "U", design=_u_design(top_rung_rule=R.REGISTERED["U"]["top_rung_rule"]), n_boot=50, n_perm=20)
    assert res["verdict"]["set"] == "uninformative" and res["informative"]["top_rung"]["in_scope_orbits_with_share_above"] == 6
    sh3 = {k: (v[:4] + [0.25] if i < 4 else v) for i, (k, v) in enumerate(sh.items())}          # exactly a tenth: allowed
    o3, s3 = toy(sh3, pr)
    assert R.analyse(o3, s3, "U", design=_u_design(top_rung_rule=R.REGISTERED["U"]["top_rung_rule"]), n_boot=50, n_perm=20)["informative"]["set"]
    # fewer than 30 radii inside the ladder
    o, s = toy(sh, pr)
    res = R.analyse(o, s, "U", design=_u_design(min_inside_ladder=41), n_boot=50, n_perm=20)
    assert res["verdict"]["set"] == "uninformative" and "inside the ladder" in " ".join(res["informative"]["why_not"])
    assert R.REGISTERED["U"]["min_inside_ladder"] == 30 and R.REGISTERED["U"]["min_spread_for_second_bar"] == 0.5


def test_strata_are_reported_and_never_decide_and_the_qualifier_is_added():
    sh, pr = _fall_tables(n=40)
    ids = list(sh)
    X = np.linspace(3.05, 8.9, 40)
    flag = [1 if x >= 5.5 else 0 for x in X]
    # P is right where the flag is 0 and too generous by 10^0.25 where it is 1
    pr = {k: ((v[1] * (10 ** 0.25 if f else 1.0)), v[1]) for (k, v), f in zip(pr.items(), flag)}
    o, s = toy(sh, pr, extra_cols={"X": X, "large_displacement": flag})
    res = R.analyse(o, s, "U", design=_u_design(), n_boot=50, n_perm=20)
    st = res["strata"]
    assert list(st["X_band"]["levels"]) == ["3 to 4", "4 to 5.5", "5.5 to 7", "7 to 9"]
    assert sum(e["n"] for e in st["X_band"]["levels"].values()) == 40
    lv = st["large_displacement"]["levels"]
    assert lv["no"]["candidates"]["PE"]["median_x"] == pytest.approx(0.0, abs=1e-9) and lv["yes"]["candidates"]["PE"]["median_x"] == pytest.approx(-0.25, abs=1e-9)
    assert lv["yes"]["expected_in_advance"] == {"median_x": -0.22, "development_orbits": 26}
    assert st["X_band"]["levels"]["4 to 5.5"]["expected_in_advance"]["median_x"] == -0.25
    # more than a quarter of the orbits are flagged: the registered qualification is added to the sentence
    assert res["large_displacement"]["qualifier_applies"] and "Qualification, registered in advance" in res["verdict"]["sentence"]
    # the deciding statistics use every in-scope orbit, flagged or not
    assert res["counts"]["in_scope_scored"] == 40 and res["bars"][0]["observed"] == pytest.approx(abs(res["bar_statistics"]["median_x_P"]))
    txt = R.to_markdown(res, development=True)
    assert "Stratum: band of the nominal period ratio X" in txt and "expected in advance" in txt and "never deciding" in txt
    # few flagged orbits: no qualification
    o, s = toy(sh, pr, extra_cols={"X": X, "large_displacement": [1] * 5 + [0] * 35})
    res = R.analyse(o, s, "U", design=_u_design(), n_boot=50, n_perm=20)
    assert not res["large_displacement"]["qualifier_applies"] and "Qualification" not in res["verdict"]["sentence"]


def test_comparators_C2_and_C3_are_scored_beside_the_primary():
    sh, pr = _fall_tables()
    pr = {k: (v[0], v[1], v[0] * 2.0) for k, v in pr.items()}          # rho_geo twice P: the cap binds on every orbit
    o, s = toy(sh, pr)
    res = R.analyse(o, s, "L", design=dict(R.REGISTERED["L"], min_in_scope=10, min_class=5, c3=1.7e-3), n_boot=50, n_perm=20)
    c = res["candidates"]
    assert set(["PE", "rho_S2", "rho_geo", "C3", "C0"]) <= set(c) and res["counts"]["cap_binds_in_scope"] == 40
    assert c["rho_geo"]["median_x"] == pytest.approx(c["PE"]["median_x"] - math.log10(2.0), abs=1e-9)
    assert c["C3"]["near_accuracy"] <= c["C0"]["near_accuracy"] + 1e-12          # no fixed radius beats the refitted one
    assert set(["P_minus_rho_S2", "P_minus_rho_geo", "P_minus_C0", "P_minus_C3"]) <= set(res["paired"])
    alt = res["other_candidates_against_the_same_bars"]
    assert alt["C3"]["L2"]["would_meet"] is False and alt["rho_geo"]["L1"]["would_meet"] is False


def test_conclusion_patterns():
    allmet = dict.fromkeys(R.CONCLUSION_SETS, "met")
    assert R.conclude(allmet)["pattern"] == "all sets"
    assert R.conclude({**allmet, "U": "level only"})["pattern"] == "seen families only"
    assert R.conclude({**allmet, "U": "not met"})["pattern"] == "seen families only"
    assert R.conclude({**allmet, "U": "uninformative"})["pattern"] == "seen families only"
    # "catalogue families only" needs "not met" on each of the three generated sets; a generated set
    # that met its bars, was "level only" or was uninformative sends the pattern to "mixed"
    # (findings repairs-R1 and coldread-H1 of the last check before the freeze)
    assert R.conclude({**allmet, "L": "not met", "H": "not met", "U": "not met"})["pattern"] == "catalogue families only"
    assert R.conclude({**allmet, "L": "not met", "U": "level only"})["pattern"] == "mixed"
    assert R.conclude({**allmet, "H": "not met", "U": "not met"})["pattern"] == "mixed"
    assert R.conclude({**allmet, "L": "not met", "U": "uninformative"})["pattern"] == "mixed"
    assert R.conclude({**allmet, "L": "not met", "H": "not met", "U": "level only"})["pattern"] == "mixed"
    assert R.conclude({**allmet, "L": "not met", "H": "not met", "U": "uninformative"})["pattern"] == "mixed"
    import itertools
    values = {k: ["met", "not met", "uninformative"] + (["level only"] if k == "U" else []) for k in R.CONCLUSION_SETS}
    found = [dict(zip(R.CONCLUSION_SETS, c)) for c in itertools.product(*[values[k] for k in R.CONCLUSION_SETS])]
    assert len(found) == 2916 and sum(R.conclude(v)["pattern"] == "catalogue families only" for v in found) == 1
    t = R.conclude({**allmet, "L": "not met", "H": "not met", "U": "not met"})["sentence"]
    assert "and not beyond them" not in t and "is therefore supported" not in t and "on none of the three generated families" in t
    # an uninformative set is never counted with the sets that missed their bars (review finding statistics-5)
    assert R.conclude({**allmet, "H": "uninformative", "U": "not met"})["pattern"] == "mixed"
    assert R.conclude({**allmet, "H": "uninformative"})["pattern"] == "mixed"                     # L and U met, H said nothing
    assert R.conclude({**allmet, "L": "not met", "U": "met"})["pattern"] == "mixed"               # U met: not "and not beyond them"
    assert R.conclude({**dict.fromkeys(R.CONCLUSION_SETS, "uninformative"), "A": "not met"})["pattern"] == "mixed"
    assert R.conclude({**dict.fromkeys(R.CONCLUSION_SETS, "not met"), "H": "uninformative"})["pattern"] == "mixed"
    assert R.conclude({**allmet, "A-orbit": "not met"})["pattern"] == "mixed"
    assert R.conclude({**allmet, "D": "not met"})["pattern"] == "mixed"
    assert R.conclude(dict.fromkeys(R.CONCLUSION_SETS, "not met"))["pattern"] == "none"
    assert R.conclude({**dict.fromkeys(R.CONCLUSION_SETS, "not met"), "U": "level only"})["pattern"] == "mixed"
    assert R.conclude({k: v for k, v in allmet.items() if k != "H"})["pattern"] == "incomplete"
    assert R.conclude(dict.fromkeys(R.CONCLUSION_SETS, "uninformative"))["pattern"] == "incomplete"
    for v in (allmet, {**allmet, "U": "level only"}, {**allmet, "L": "not met", "H": "not met", "U": "not met"}, dict.fromkeys(R.CONCLUSION_SETS, "not met")):
        t = R.conclude(v)["sentence"]
        assert "regular over 2,000 periods" in t and "{" not in t
        assert "at least half of a cloud of neighbours" in t          # the rule is printed whole (finding coldread-H6)
    # the sentence of a full pass names the tuned numbers (finding coldread-H7)
    assert "tuned on two of the seen families" in R.conclude(allmet)["sentence"] and "sampled regions" in R.conclude(allmet)["sentence"]
    # a pass on the seen families is never worded as transfer
    assert "does not show that the rule transfers" in R.conclude({**allmet, "U": "level only"})["sentence"]


def test_bars_on_the_difference_P_minus_C0_are_decided_on_one_quotient_of_whole_numbers():
    """Finding coldread-F2 of the last check before the freeze: a difference that equals its bar
    exactly counts as met ("at least"). The difference of two rounded shares can fall a rounding
    step below the bar; one quotient of whole numbers cannot."""
    from fractions import Fraction
    assert not (12 / 100 - 2 / 100 >= 0.10) and (12 - 2) / 100 >= 0.10          # the case of the finding
    for n in range(1, 800):
        for d in range(0, n + 1):
            assert ((d / n) >= 0.10) == (Fraction(d, n) >= Fraction(1, 10)), (d, n)
            assert ((d / n) >= 0.03) == (Fraction(d, n) >= Fraction(3, 100)), (d, n)
    # the statistic of the script is that quotient: 100 near pairs, P right on 12 more... built by hand
    rng = np.random.default_rng(11)
    for _ in range(40):
        n_orb = int(rng.integers(5, 40))
        share = rng.integers(0, 33, size=(n_orb, 7)) / 32.0
        rungs = 10.0 ** (-3 + 0.25 * np.arange(7))
        E = R.Engine(rungs, share)
        p = E.rho50 * 10 ** rng.normal(0, 0.3, n_orb)
        scope = rng.random(n_orb) < 0.8
        if not (E.n_near * scope).sum():
            continue
        S = R.Scorer(E, {R.PRIMARY: p}, scope)
        W = np.vstack([np.ones(n_orb), rng.integers(0, 4, n_orb).astype(float)])
        st = S.bar_statistics(W)
        for b in range(2):
            n_near = float((W[b] * scope) @ E.n_near)
            if n_near == 0:
                continue
            right_p = float((W[b] * scope) @ S.k[R.PRIMARY])
            right_c0 = float(((W[b] * scope) @ E.kcut).max())
            assert st["diff_P_C0"][b] == (right_p - right_c0) / n_near                  # exactly this quotient
            assert st["diff_P_C0"][b] == pytest.approx(st["near_P"][b] - st["near_C0"][b], abs=1e-12)


def test_clause_on_sampling_of_set_L_only_where_the_size_bar_was_met_and_the_second_was_not():
    """Finding coldread-H4 of the last check before the freeze."""
    rng = np.random.default_rng(2)
    design = dict(R.REGISTERED["L"], min_in_scope=10, min_class=5, c3=1.7e-3)

    def run(factor, spread):
        sh, pr = {}, {}
        for i in range(40):
            r = 2e-3 * 10 ** rng.normal(0, 0.3)
            sh[f"o{i:02d}"] = [1.0 if q < r else 0.0 for q in RUNGS]
            pr[f"o{i:02d}"] = (r * factor * 10 ** rng.normal(0, spread), 2e-3)
        o, s = toy(sh, pr)
        return R.analyse(o, s, "L", design=design, n_boot=50, n_perm=20)

    seen = set()
    for factor, spread in ((1.0, 0.02), (10.0, 0.02), (1.0, 3.0)):
        res = run(factor, spread)
        bars = {b["id"]: b["met"] for b in res["bars"]}
        has = "misses it by sampling alone" in res["verdict"]["sentence"]
        assert has == (res["verdict"]["set"] == "not met" and bars["L1"] is True and bars["L2"] is not True), (factor, spread, bars)
        seen.add((bars["L1"], bars["L2"]))
        if has:
            assert "says nothing about the cause of the miss" in res["verdict"]["sentence"]
    assert (False, True) in seen or (False, False) in seen          # a miss of the size bar was among the cases: no clause there


def test_rehearsal_overrides_are_refused_in_the_test_phase():
    sc = {"analyse_as": "U", "horizon": {"n_periods": 2000}, "second_measurement": {"n_periods": 8000}, "rehearsal_design_overrides": {"min_in_scope": 10}}
    d, notes = R.design_for_run("U", sc, "development_rehearsal")
    assert d["min_in_scope"] == 10 and notes and R.REGISTERED["U"]["min_in_scope"] == 40
    with pytest.raises(SystemExit):
        R.design_for_run("U", sc, "test")
    # the horizons of a rehearsal may differ; in the test phase they must be the registered ones
    d, notes = R.design_for_run("D", {"horizon": {"n_periods": 1000}, "second_measurement": {"n_periods": 2000}}, "development_rehearsal")
    assert (d["horizon"]["main"], d["horizon"]["long"]) == (1000, 2000) and len(notes) == 2
    with pytest.raises(SystemExit):
        R.design_for_run("D", {"horizon": {"n_periods": 1000}}, "test")
    d, notes = R.design_for_run("D", {"horizon": {"n_periods": 2000}, "second_measurement": {"n_periods": 8000}}, "test")
    assert d == R.REGISTERED["D"] and notes == []
    assert R.design_of_config_set("dev_x", {"analyse_as": "H"}) == "H" and R.design_of_config_set("U", {}) == "U"
    assert R.design_of_config_set("dev_y", {"development_set": "R3"}) == "D" and R.design_of_config_set("dev_z", {}) is None


def test_generated_stand_ins_through_the_pipeline_format_give_the_direct_numbers():
    """L, H and U (hier114 development orbits standing in for hpro114): written in the column
    layout of r3_tables.py, read back by from_pipeline, and analysed; the bar statistics equal
    those of the direct call. Nothing of hpro114 is read."""
    import st06_end_to_end as S6
    for name, n_scope, n_neg in (("L", 55, 9), ("H", 53, 7), ("U", 53, 7)):
        o, s = L.stand_in(name)
        assert not any("hpro" in str(i) for i in o["orbit"])
        d = L.dev_design(name, min_neighbours_share=0.0)
        long = L.hier_long() if name == "U" else None
        if name == "U":
            d["second_measurement"] = dict(d["second_measurement"], planned_orbits=8)
        a = R.analyse(o, s, name, shares_long=long, design=d, n_boot=100, n_perm=20)
        t, c = S6.to_pipeline(o, s, name, 2000, long=long, long_horizon=8000)
        assert set(t["verdict"]) == {"stable", "unstable"} and (t.loc[t["verdict"] == "unstable", "PE"] == 0).all()
        o2, s2, l2 = R.from_pipeline(t, c)
        b = R.analyse(o2, s2, name, shares_long=l2, design=d, n_boot=100, n_perm=20)
        assert a["counts"]["in_scope_scored"] == b["counts"]["in_scope_scored"] == n_scope and b["counts"]["negative_controls_scored"] == n_neg
        for k, v in a["bar_statistics"].items():
            assert b["bar_statistics"][k] == pytest.approx(v, abs=1e-14), (name, k)
        assert a["verdict"]["set"] == b["verdict"]["set"] == {"L": "met", "H": "met", "U": "level only"}[name]
        assert b["rho50_check_against_table"]["consistent"] and b["primary"]["check_against_min_of_rho_geo_and_cap"]["orbits_that_differ_by_more_than_1e-9"] == 0
        if name == "U":
            assert b["second_measurement"]["passed"] and b["second_measurement"]["orbits_scored"] == 8
            assert set(b["strata"]["X_band"]["levels"]) == {"3 to 4", "4 to 5.5", "5.5 to 7", "7 to 9"}
        if name == "H":
            lv = b["strata"]["X_band"]["levels"]
            assert [lv[k]["n"] for k in ("1 to 1.5", "1.5 to 2.5", "2.5 to 4", "4 to 8")] == [9, 11, 15, 18]
            assert b["strata"]["large_displacement"]["levels"]["yes"]["n"] == 26
            # the orbit-level reading at 0.133 of results/118_cap_judge/verdict.md, section 8.2: P right for 44 of 53
            assert b["candidates"]["PE"]["orbit_level"]["0.133"]["in_scope_only"]["right"] == 44
            assert b["reported_apart"]["negative_controls"]["pairs"] == 154 and b["reported_apart"]["negative_controls"]["pairs_at_least_half_regular"] == 2
        if name == "L":
            ol = b["candidates"]["PE"]["orbit_level"]
            assert (ol["0.00316"]["in_scope_only"]["right"], ol["0.00562"]["in_scope_only"]["right"]) == (44, 47)
            assert b["strata"]["beta_band"]["levels"]["0.08 to 0.12"]["n"] == 12


def test_blindness_of_the_family_not_seen_in_the_sources():
    """No file of experiment 112 and not the analysis script opens anything of hpro114: the
    generator module and the result folder of the prograde family are not named as a path."""
    for f in list(HERE.glob("*.py")) + [ROOT / "experiments" / "110_round3_test" / "r3_analyse.py"]:
        if f.name == "test_r3_analyse.py":
            continue
        src = f.read_text()
        assert "unseen_family_pro" not in src and "114_unseen_family" not in src, f.name
