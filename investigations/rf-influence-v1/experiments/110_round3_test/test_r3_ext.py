"""Tests of what the decisions of 26 December 2026 add to the round-3 test pipeline (experiment
110): the primary PE and its readings, comparator C3, the generated sets L, H and U, their strata,
the selection rules, the second measurement of set U, the freeze guard for the six sets.
DEVELOPMENT PHASE; nothing is frozen.

Run from the campaign folder (about one minute, one process):
    .env/bin/python -m pytest experiments/110_round3_test/test_r3_ext.py -q -p no:cacheprovider

Every orbit that a test computes on is a DEVELOPMENT orbit: a row of the stored preparation files
of experiments 080, 090, 113 or 116. No orbit of a test set is prepared, predicted or measured, and
NOTHING is computed for any orbit of the family hpro114 (the tests only count its list and check
that the pipeline refuses its ids). Of the test lists, ids and family parameters are read and
compared by counts; no id is printed, and assertions on them compare numbers so that a failure
prints no id either. RFI_UNSEAL_LOCKBOX is never set.

Tests that read stored outputs are skipped when those are missing:
    results/110_round3_test/dev_checks/caps_check_summary.json        (r3_dev_checks.py caps)
    results/110_round3_test/dev_checks/levelshift_check_summary.json  (r3_dev_checks.py levelshift)
    results/110_round3_test/rehearsal_dev_v4/                         (the rehearsal and r3_dev_checks.py rehearsal)
"""
from __future__ import annotations

import copy
import importlib.util
import json
import math
import os
import pathlib
import sys

import numpy as np
import pandas as pd
import pytest

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import r3_lib as RL  # noqa: E402
import r3_candidates as C  # noqa: E402
import r3_caps as CAP  # noqa: E402
import r3_predict as P  # noqa: E402
import r3_run as RUN  # noqa: E402
import r3_sets as S  # noqa: E402
import r3_tables as T  # noqa: E402
import r3_workers as W  # noqa: E402

DEV = RL.RESULTS / "dev_checks"
REH = RL.RESULTS / "rehearsal_dev_v4"
J118 = ROOT / "results" / "118_cap_judge"
PREP_L = ROOT / "results" / "113_lagrange_dev" / "dev_prep.jsonl"
PREP_H = ROOT / "results" / "116_hier_dev" / "dev_prep.jsonl"
R3 = ROOT / "results" / "090_replication" / "R3"
R4 = ROOT / "results" / "090_replication" / "R4"
RUN080 = ROOT / "results" / "080_lockbox" / "liliao_large__nonhier135445"
SETS = ("A", "D", "C2", "L", "H", "U")


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def FC():
    return _load(ROOT / "experiments" / "118_cap_judge" / "final_candidates.py", "final_candidates_118_original")


@pytest.fixture(scope="module")
def cfg_test():
    return json.loads((HERE / "config_round3.json").read_text())


@pytest.fixture(scope="module")
def cfg_reh():
    return json.loads((HERE / "config_rehearsal.json").read_text())


@pytest.fixture(scope="module")
def radii118():
    return pd.read_csv(J118 / "orbit_radii.csv").set_index(["set", "id"])


def _prep(path, oid):
    for r in RL.read_jsonl(path):
        if r["id"] == oid:
            return r
    raise KeyError("prep row not found")


def _item(prep, n=2000, mid=1000, seed_index=0, **more):
    p = {"orb": prep["orb"], "twist": prep["twist"], "label": {"verdict": "stable"}, "refine": prep.get("refine")}
    return dict({"id": prep["id"], "set": "dev", "prep": p, "stored_label": None, "n_periods": n, "mid": mid, "long": None,
                 "lin_seed_index": seed_index, "scope": None}, **more)


# ---------------------------------------------------------------------------------------------
# r3_caps.py: the copy against the original of experiment 118
# ---------------------------------------------------------------------------------------------
def test_caps_constants_equal_the_original(FC):
    for name in ("SHARE", "GEO_SEED", "GEO_NDIR", "GEO_PHASE_STEP", "COV_SEED", "COV_NDIR", "C_E", "C_N", "N_ANGLE",
                 "TANGENT_FLOOR", "EIG_TOL", "TURN_MAX", "K_MAX", "K_TOL", "TOL", "PAIRS"):
        assert getattr(CAP, name) == getattr(FC, name), name
    assert CAP.PRIMARY == FC.PRIMARY_OF_LOGBOOK_ENTRY_17 == "PE"
    assert (CAP.C_E, CAP.C_N) == (1.41, 5.12)
    assert list(CAP.GEO_SEED) == list(C.GEO_SEED) and CAP.GEO_NDIR == C.GEO_NDIR and CAP.GEO_PHASE_STEP == C.GEO_PHASE_STEP
    assert (FC.N_PHASES, FC.N_FINE, FC.ORDER_CAP) == (P.G, P.N_FINE, C.ORDER_CAP)
    assert FC.SCOPE == {"angle_min_distance": P.SCOPE_DEFAULT["min_angle_distance_from_0_and_half"],
                        "min_turns": P.SCOPE_DEFAULT["min_turns_in_horizon"], "line_order_cap": P.SCOPE_DEFAULT["max_line_order"]}
    assert (FC.F_ORDER[1], FC.F_ORDER[2], FC.F_ORDER[3], FC.F_ORDER[4]) == (C.GEO_F12, C.GEO_F12, C.GEO_F3, C.GEO_F4)


def test_caps_pure_functions_equal_the_original(FC):
    rng = np.random.default_rng(20261226)
    for _ in range(20):
        pts = np.abs(rng.standard_normal((300, 2)))
        assert np.array_equal(CAP.pareto_front(pts), FC.pareto_front(pts))
        v, wt = rng.standard_normal(50), rng.random(50)
        assert CAP.half_weight_level(v, wt) == FC.half_weight_level(v, wt)
        c = rng.standard_normal((16, 2, 4)) + 1j * rng.standard_normal((16, 2, 4))
        w = rng.random(16)
        front = FC.pareto_front(pts)
        assert CAP.E_perp(c, w, front) == FC.E_perp(c, w, front)
        assert CAP.E_perp(c, w, front, CAP.COV_SEED, CAP.COV_NDIR, 1, 8) == FC.E_perp(c, w, front, FC.COV_SEED, FC.COV_NDIR, 1)
        # the vertices of the upper hull give the same value as all points (dense reading)
        assert CAP.E_perp(c, w, CAP.hull_vertices(front)) == pytest.approx(CAP.E_perp(c, w, front), rel=1e-13)
        rg, rs2, rc, e, n3 = (float(x) for x in np.abs(rng.standard_normal(5)) + 1e-3)
        assert CAP.radii_of_orbit(rg, rs2, rc, e, n3) == FC.radii_of_orbit(rg, rs2, rc, e, n3)
        for which in ("PE", "PN", "rho_geo"):
            assert CAP.primary(rg, e, n3, which) == FC.primary(rg, e, n3, which)
        assert CAP.N3(e, n3) == FC.N3(e, n3) and CAP.cap_E(e) == FC.cap_E(e) and CAP.cap_N(n3) == FC.cap_N(n3)
        assert CAP.capped(rg, e, n3) == FC.capped(rg, e, n3) and CAP.cap_binds(rg, e) == FC.cap_binds(rg, e)
    assert np.array_equal(CAP.cloud_directions((20261228, 1), 128), FC.cloud_directions((20261228, 1), 128))
    assert np.array_equal(CAP.cloud_directions((20261228, 1), 128), C.fixed_directions((20261228, 1), 128))
    with pytest.raises(ValueError):
        CAP.primary(1.0, 1.0, 1.0, "something else")


def test_caps_undefined_cases(FC):
    nan, inf = math.nan, math.inf
    assert math.isnan(CAP.capped(nan, 1.0)) and math.isnan(CAP.capped(1.0, nan)) and math.isnan(CAP.capped(-1.0, 1.0))
    assert CAP.capped(inf, 0.5) == 0.5 and CAP.capped(0.3, 0.3) == 0.3 and not CAP.cap_binds(0.3, 0.3)       # binding is strict
    assert CAP.cap_binds(0.3, 0.2) and not CAP.cap_binds(0.2, 0.3) and not CAP.cap_binds(nan, 0.3)
    assert math.isnan(CAP.cap_E(0.0)) and math.isnan(CAP.cap_E(nan)) and math.isnan(CAP.cap_N(-1.0))
    assert math.isnan(CAP.N3(None, 1.0)) and math.isnan(CAP.N3(1.0, 0.0)) and CAP.N3(4.0, 0.25) == 1.0
    assert math.isnan(CAP.primary(nan, 1.0, 1.0, "PE")) and math.isnan(CAP.primary(0.1, nan, 1.0, "PE"))
    assert CAP.primary(0.1, nan, 1.0, "PN") == 0.1 and CAP.primary(inf, 2.0, nan, "PE") == pytest.approx(1.41 / 2.0)
    assert math.isnan(CAP.E_perp(np.zeros((4, 2, 4), dtype=complex), np.ones(4), np.zeros((0, 2))))
    shape = {"shape_points": np.array([[1.0, 2.0]]), "n_turning": 0, "n_eval": 8}
    c, w = np.ones((8, 2, 4), dtype=complex), np.ones(8)
    e, info = CAP.e_perp_checked(c, w, shape, 0.0)
    assert e > 0 and info["reason"] == "" and info["report_apart"] is False
    assert math.isnan(CAP.e_perp_checked(c, w, shape, 0.0, rigid=True)[0])
    assert math.isnan(CAP.e_perp_checked(c, w, shape, 1e-3)[0])                         # eigenvalue miss above 1e-4
    assert math.isnan(CAP.e_perp_checked(c, w, dict(shape, n_turning=8), 0.0)[0])       # every phase a turning point
    assert CAP.e_perp_checked(c, w, dict(shape, n_turning=9, n_eval=2048), 0.0)[1]["report_apart"] is True
    assert math.isnan(CAP.e_perp_checked(c, w, shape, 0.0, omega=(math.nan, 0.2))[0])


def test_hull_vertices():
    pts = np.array([[0.0, 3.0], [1.0, 2.9], [2.0, 2.0], [2.9, 1.0], [3.0, 0.0], [1.0, 1.0], [2.0, 1.0]])
    h = CAP.hull_vertices(pts)
    assert {tuple(x) for x in h} == {(0.0, 3.0), (1.0, 2.9), (2.0, 2.0), (2.9, 1.0), (3.0, 0.0)}
    rng = np.random.default_rng(3)
    for _ in range(10):
        p = np.abs(rng.standard_normal((500, 2)))
        a = np.abs(rng.standard_normal((64, 2)))
        assert np.allclose((a @ p.T).max(axis=1), (a @ CAP.hull_vertices(p).T).max(axis=1), rtol=1e-14, atol=0)


@pytest.mark.parametrize("path,oid,set118", [(PREP_L, "lag113-D019", "lagrange_all"), (PREP_H, "hier116-D036", "hier114")])
def test_shape_points_and_E_perp_equal_the_original_live(FC, radii118, path, oid, set118):
    """One Lagrange and one hier114 development orbit: the linear frame of experiment 118 and the
    pipeline's mode projections with shape points give the same E_perp, and the radii equal the
    stored table of experiment 118. Both orbits are ones on which the excursion cap binds."""
    p = _prep(path, oid)
    om = p["twist"]["omega"]
    fr = FC.linear_frame(p["orb"], om)
    e0, info0 = FC.E_perp_of_orbit(p["orb"], om, frame=fr)
    mp = P.mode_projections(p["orb"], om, with_shape=True)
    e1, info1 = CAP.e_perp_checked(mp["c"], mp["w"], mp["shape"], mp["eig_miss"], rigid=bool(p["orb"].get("rigid")), omega=om)
    assert e1 == pytest.approx(e0, rel=1e-11) and info1["turning_points"] == info0["turning_points"]
    assert mp["shape"]["n_eval"] == fr["n_eval"] == 2048 and mp["eig_miss"] == pytest.approx(fr["eig_miss"], abs=1e-9)
    assert np.max(np.abs(np.abs(mp["c"]) - np.abs(fr["c"]))) < 1e-9 * np.max(np.abs(fr["c"]))     # equal up to the phase of v_j
    row = P.predict_orbit(_item(p))
    ref = radii118.loc[(set118, oid)]
    for col in ("rho_geo", "E_perp", "PE", "PN", "rho_S2", "PEN", "cap_E", "cap_N", "N3", "rho_cov_c", "rho_cov_c_PE"):
        assert row[col] == pytest.approx(ref[col], rel=1e-9), col
    assert row["P"] == row["PE"] == min(row["rho_geo"], row["cap_E"]) and row["PE_binds"] == 1 and row["primary_name"] == "PE"
    assert row["h3_max"] == p["twist"]["h3_max"] and row["P_abstains"] == 0 and row["twist_shifted_start"] == 0
    assert row["P_dense"] == pytest.approx(min(row["rho_geo_dense"], 1.41 / row["E_perp_dense"]))
    assert row["km_agree"] == 1 and row["K"] == 1 and row["in_scope"] == 1 and math.isnan(row["C3"])


def test_cover_of_record_equals_the_original_live(FC):
    """A record of three circuits (development set R3) and a record of one circuit (R4)."""
    for folder, K in ((R3, 3), (R4, 1)):
        p = RL.read_jsonl(folder / "prep.jsonl")[0]
        om = p["twist"]["omega"]
        a, b = CAP.cover_of_record(p["orb"], om), FC.cover_of_record(p["orb"], om)
        assert a["K"] == b["K"] == K and a["m"] == b["m"] and a["mismatch"] == b["mismatch"]
        pr = P.primitive(p["orb"], om)
        assert pr["km_agree"] == 1 and pr["K"] == K and pr["K_C"] == K


def test_the_cap_is_undefined_means_the_primary_abstains(monkeypatch):
    p = _prep(PREP_H, "hier116-D000")
    real = CAP.e_perp_checked
    monkeypatch.setattr(CAP, "e_perp_checked", lambda *a, **k: (math.nan, dict(real(*a, **k)[1], reason="made up")))
    row = P.predict_orbit(_item(p, numbers={"C3": 0.128}))
    assert row["status"] == "ok" and math.isnan(row["P"]) and math.isnan(row["PE"]) and math.isfinite(row["rho_geo"])
    assert row["P_abstains"] == 1 and "cap of the primary" in row["abstain_reason"] and row["in_scope"] == 1
    assert row["PN"] == row["rho_geo"] and row["C3"] == 0.128          # the other readings are not affected


def test_caps_check_on_415_development_orbits():
    f = DEV / "caps_check_summary.json"
    if not f.exists():
        pytest.skip("run r3_dev_checks.py caps first")
    s = json.loads(f.read_text())
    assert s["rows_of_orbit_radii_csv"] == 415 == s["rows_prepared_from_stored_rows"] == s["rows_ok"] and s["errors"] == []
    for col in ("rho_geo", "E_perp", "PE", "PN", "rho_S2"):
        assert s["largest_relative_difference"][col]["n_compared"] == 415
        assert s["largest_relative_difference"][col]["max"] < 1e-9, col
    assert s["all_five_within_1e-9"] is True
    by = s["by_set"]
    assert {k: v["orbits"] for k, v in by.items()} == {"opened": 141, "R4": 48, "R3": 48, "R2b": 38, "pilot2": 32,
                                                      "lagrange_all": 55, "hier114": 53}
    assert all(v["K_and_m_three_calculations_agree"] == v["orbits"] and v["P_abstains"] == 0 for v in by.values())
    assert by["R3"]["K_values"] == {"3": 48} and by["hier114"]["PE_binds"] == 3 and by["opened"]["PE_binds"] == 0
    assert sum(v["PE_binds"] for k, v in by.items() if k not in ("lagrange_all", "hier114")) == 0     # no catalogue orbit


# ---------------------------------------------------------------------------------------------
# comparator C3
# ---------------------------------------------------------------------------------------------
def test_C3_file(cfg_test, cfg_reh, radii118):
    c3 = cfg_test["candidates"]["comparator_C3"]
    f = ROOT / c3["file"]
    assert RL.sha256(f) == c3["sha256"] and c3["file"] in RL.FREEZE_FILES
    d = json.loads(f.read_text())
    assert set(d["radii"]) == set(SETS) and d["source_sha256"] == RL.sha256(J118 / "orbit_radii.csv")
    for key in SETS:
        assert cfg_test["sets"][key]["C3_key"] == key
        assert RUN.c3_radius(cfg_test, cfg_test["sets"][key]) == d["radii"][key]["C3"] > 0
    assert d["radii"]["U"]["development_sets"] == ["hier114", "lagrange_all"] and d["radii"]["U"]["n_orbits"] == 55 + 53
    scope = pd.read_csv(DEV / "caps_check.csv").set_index(["set", "orbit_id"])["in_scope"]
    for key, sets in (("A", ["opened"]), ("D", ["R3"]), ("C2", ["R4", "pilot2"]), ("L", ["lagrange_all"]), ("H", ["hier114"]),
                      ("U", ["hier114", "lagrange_all"])):
        sub = radii118.loc[sets]
        ins = sub[[scope.loc[i] == 1 for i in sub.index]]
        assert d["radii"][key]["C3"] == float(np.median(sub["rho50"])) and d["radii"][key]["n_orbits"] == len(sub)
        assert d["radii"][key]["for_information_median_over_the_in_scope_orbits_only"] == float(np.median(ins["rho50"]))
    # the analysis script of the statistics agent holds the same six numbers and compares the column C3 with them
    text = (HERE / "r3_analyse.py").read_text()
    for key in SETS:
        assert f'"c3": {d["radii"][key]["C3"]!r}' in text, key
    bad = copy.deepcopy(cfg_test)
    bad["candidates"]["comparator_C3"]["sha256"] = "0" * 64
    with pytest.raises(SystemExit):
        RUN.c3_radius(bad, bad["sets"]["A"])
    assert RUN.c3_radius(cfg_reh, cfg_reh["sets"]["dev_U"]) == d["radii"]["U"]["C3"]


# ---------------------------------------------------------------------------------------------
# the sets L, H, U: lists, exclusion lists, strata
# ---------------------------------------------------------------------------------------------
def test_numbers_of_decision_U3(cfg_test):
    s = cfg_test["sets"]
    assert list(s) == ["A", "D", "C2", "L", "H", "U"] == cfg_test["order_of_sets"]
    for name, n_rungs, lo, hi, n_cand in (("L", 17, 1e-5, 0.1, 480), ("H", 22, 1e-5, 1.0, 1200), ("U", 25, 1e-5, 0.562, 600)):
        sc = s[name]
        lad = sc["rho_ladder"]
        assert len(lad) == n_rungs and lad[0] == lo and lad[-1] == hi and lad == sorted(lad) and len(set(lad)) == n_rungs
        assert sc["n_neighbours"] == 32 and sc["horizon"] == {"n_periods": 2000, "mid": 1000}
        assert sc["quota"] == {"in_scope": 64, "linearly_unstable": 16} and sc["n_candidates_expected"] == n_cand
        assert sc["kind"] == "generated_walk" and sc["label_source"] == "labeller_A_rung0"
        assert RL.sha256(ROOT / sc["generator"]["module"]) == sc["generator"]["sha256"]
        assert sc["generator"]["module"] in RL.FREEZE_FILES
    text = (ROOT / "experiments" / "116_hier_dev" / "h_lib.py").read_text()      # its ladder is compared as text
    assert "LADDER = [1e-5, 3.16e-5, 1e-4, 3.16e-4, 1e-3, 1.78e-3, 3.16e-3, 5.62e-3, 1e-2, 1.78e-2,\n" \
           "          0.0316, 0.0422, 0.0562, 0.075, 0.1, 0.133, 0.178, 0.237, 0.316, 0.422, 0.562, 1.0]" in text
    assert s["H"]["rho_ladder"] == [1e-5, 3.16e-5, 1e-4, 3.16e-4, 1e-3, 1.78e-3, 3.16e-3, 5.62e-3, 1e-2, 1.78e-2,
                                    0.0316, 0.0422, 0.0562, 0.075, 0.1, 0.133, 0.178, 0.237, 0.316, 0.422, 0.562, 1.0]
    fine = [0.00316, 0.00422, 0.00562, 0.0075, 0.01, 0.0133, 0.0178, 0.0237, 0.0316, 0.0422, 0.0562, 0.075, 0.1, 0.133, 0.178,
            0.237, 0.316, 0.422, 0.562]                       # FINE_PRO of experiments/114_unseen_family/u04_pilot_neighbours.py
    assert s["U"]["rho_ladder"] == [1e-5, 3.16e-5, 1e-4, 3.16e-4, 1e-3, 1.78e-3] + fine
    assert s["L"]["rho_ladder"][4:] == [1e-4, 1.78e-4, 3.16e-4, 5.62e-4, 1e-3, 1.78e-3, 3.16e-3, 5.62e-3, 1e-2, 1.78e-2, 3.16e-2,
                                        5.62e-2, 0.1]         # the ladder of experiment 113
    assert s["L"]["search_limits"] == {"linearly_unstable": 21} and s["H"]["search_limits"] == {"linearly_unstable": 0}
    assert s["U"]["search_limits"] == {"linearly_unstable": 208}
    assert s["H"]["strata"]["X_band_edges"] == [1.0, 1.5, 2.5, 4.0, 8.0] and s["H"]["strata"]["large_displacement"] is True
    assert s["U"]["strata"]["X_band_edges"] == [3.0, 4.0, 5.5, 7.0, 9.0] and s["U"]["strata"]["large_displacement"] is True
    assert s["L"]["strata"]["beta_band"] == [0.08, 0.12] and cfg_test["strata"]["large_displacement_threshold"] == 0.05
    sm = s["U"]["second_measurement"]
    assert (sm["groups"], sm["first_n"], sm["rungs"], sm["n_periods"], sm["horizons"]) == (["in_scope"], 12, "around_the_fall", 8000,
                                                                                         [2000, 4000, 8000])
    assert "second_measurement" not in s["L"] and "second_measurement" not in s["H"]
    assert s["H"]["generator"]["snapshot_sha256"] == "11838e618c8caca0fd8e8804be0087979cd857d549f0729ecad4da951be17aec"
    assert s["U"]["generator"]["snapshot_sha256"] == "6a14214c1ccabdccaf91c36a1da61689bd2a434e3d7e0485339158a930d81dc0"
    assert "exclusion_list" not in s["U"]
    for name in ("L", "H"):
        ex = s[name]["exclusion_list"]
        assert RL.sha256(ROOT / ex["file"]) == ex["sha256"] and ex["file"] in RL.FREEZE_FILES
    # decision U5
    assert s["A"]["measure_groups"] == ["in_scope", "linearly_unstable"] and s["A"]["label_source"] == "labeller_A_rung0_direct"
    assert all("prefilter" not in sc for sc in s.values())
    assert cfg_test["recheck_tol"]["k_step"] == 8 and cfg_test["recheck_tol"]["enabled"] is True
    assert cfg_test["max_workers"] == 12 == RL.HARD_MAX_WORKERS


def test_lists_of_L_and_H_and_their_exclusion_lists(cfg_test):
    """Ids and family parameters of the test lists are read; nothing is computed on a candidate."""
    for name, n, n_excl in (("L", 480, 227), ("H", 1200, 82)):
        sc = cfg_test["sets"][name]
        entries, recs, info = S.generated_entries(sc)
        assert len(entries) == n == info["n_records_of_the_generator"] and info["ids_unique"]
        assert info["candidates_dropped_by_the_exclusion_list"] == 0 and info["exclusion_list"]["n_entries"] == n_excl
        assert info["smallest_relative_parameter_distance_to_an_exclusion_entry"] > 1e-4
        assert [e["lin_seed_index"] for e in entries] == list(range(n)) and set(recs) == {e["id"] for e in entries}
        assert all(S.is_test_or_blind_id(e["id"]) for e in entries)
        names = sc["parameters"]["names"]
        assert all(set(f"par_{k}" for k in names) <= set(e) for e in entries)
        # an entry of the exclusion list with the parameters of candidate 3 removes candidate 3 and renumbers nothing
        real = S.read_exclusion_list
        third = {k: entries[3][f"par_{k}"] for k in names}
        try:
            S.read_exclusion_list = lambda sc_: (real(sc_)[0] + [third], real(sc_)[1])
            e2, r2, i2 = S.generated_entries(sc)
        finally:
            S.read_exclusion_list = real
        assert len(e2) == n - 1 and i2["candidates_dropped_by_the_exclusion_list"] == 1
        assert [e["lin_seed_index"] for e in e2] == [k for k in range(n) if k != 3]
        bad = copy.deepcopy(sc)
        bad["exclusion_list"]["sha256"] = "0" * 64
        with pytest.raises(SystemExit):
            S.generated_entries(bad)
    lo, hi = cfg_test["sets"]["L"]["strata"]["beta_band"]
    assert (lo, hi) == (0.08, 0.12)


def test_list_of_U_is_counted_and_nothing_else(cfg_test):
    """The blind family: the generator's own check of its stored list, the number of records and
    the form of the ids. Nothing is computed, and no record is looked at beyond its id."""
    sc = cfg_test["sets"]["U"]
    entries, recs, info = S.generated_entries(sc)
    assert len(entries) == 600 and info["ids_unique"] and info["exclusion_list"] is None
    assert all(str(e["id"]).startswith("hpro114-T") for e in entries)
    bad = copy.deepcopy(sc)
    bad["generator"]["snapshot_sha256"] = "0" * 64
    from rfi_r3 import catalog_round3 as cat3
    with pytest.raises(cat3.SealRefusal):
        S.generated_entries(bad)


def test_a_generator_whose_stored_list_does_not_hold_is_refused(tmp_path):
    from rfi_r3 import catalog_round3 as cat3
    mod = tmp_path / "fake_family.py"
    mod.write_text("SNAPSHOT_SHA256 = 'abc'\n\ndef _snapshot_ok():\n    return False\n\ndef test_list():\n    raise RuntimeError('built again')\n")
    with pytest.raises(cat3.SealRefusal):
        cat3.load_generated(str(mod), "test_list", require_snapshot=True, snapshot_sha256="abc")
    mod2 = tmp_path / "fake_family2.py"
    mod2.write_text("def test_list():\n    return []\n")
    with pytest.raises(cat3.SealRefusal):
        cat3.load_generated(str(mod2), "test_list", require_snapshot=True, snapshot_sha256="abc")


def test_strata_from_parameters(cfg_test):
    H, U, L = (cfg_test["sets"][k] for k in ("H", "U", "L"))
    f = S.strata_from_parameters
    assert f(H, {"X": 1.0})["X_band"] == "1 to 1.5" and f(H, {"X": 1.5})["X_band"] == "1.5 to 2.5"
    assert f(H, {"X": 3.99})["X_band"] == "2.5 to 4" and f(H, {"X": 8.0})["X_band"] == "4 to 8"      # the last band holds its upper edge
    assert f(H, {"par_X": 4.0})["X_band"] == "4 to 8" and f(H, {"X": 8.5})["X_band"] == "outside"
    assert [f(U, {"X": x})["X_band"] for x in (3.0, 4.0, 5.5, 7.0, 9.0, 2.9)] == ["3 to 4", "4 to 5.5", "5.5 to 7", "7 to 9", "7 to 9", "outside"]
    assert f(L, {"beta": 0.08})["beta_band"] == "0.08 to 0.12" == f(L, {"beta": 0.12})["beta_band"]
    assert f(L, {"beta": 0.1201})["beta_band"] == "rest" and f(L, {"beta": 1.0})["beta_band"] == "rest"
    assert f(cfg_test["sets"]["A"], {"X": 2.0}) == {}


def test_level_shift_is_that_of_the_stored_draws():
    """The stratum "large displacement" uses the draws of the neighbour runs themselves: for one
    hier114 development orbit the median equals the median of the stored field level_shift."""
    p = _prep(PREP_H, "hier116-D001")
    cfg = json.loads((HERE / "config_round3.json").read_text())
    ladder = cfg["sets"]["H"]["rho_ladder"]
    got = P.level_shift_at(p["orb"], 0.21, ladder, 32, 20261224)
    assert got["rung"] == 0.237 and got["rung_index"] == ladder.index(0.237) and got["n_draws"] == 32
    stored = [r["level_shift"] for r in RL.read_jsonl(ROOT / "results/116_hier_dev/dev_neighbours.jsonl")
              if r["orbit"] == "hier116-D001" and r["rho_index"] == got["rung_index"]]
    assert len(stored) == 32 and got["median"] == float(np.median(stored)) and got["max"] == max(stored)
    assert P.level_shift_at(p["orb"], math.inf, ladder, 2, 20261224)["rung"] == 1.0
    assert P.level_shift_at(p["orb"], 1e-9, ladder, 2, 20261224)["rung_index"] == 0
    assert P.level_shift_at(p["orb"], math.nan, ladder, 2, 20261224) is None
    assert P.level_shift_at(p["orb"], 0.0, ladder, 2, 20261224) is None
    row = P.predict_orbit(_item(p, level_shift={"ladder": ladder, "n_neighbours": 32, "base_seed": 20261224, "threshold": 0.05},
                                extra={"X": 6.63, "X_band": "4 to 8"}))
    assert row["large_displacement"] == 1 and row["level_shift_median_at_rung_nearest_P"] > 0.05 and row["X_band"] == "4 to 8"


def test_levelshift_check_reproduces_26_of_53():
    f = DEV / "levelshift_check_summary.json"
    if not f.exists():
        pytest.skip("run r3_dev_checks.py levelshift first")
    s = json.loads(f.read_text())
    assert s["orbits"] == 53 and s["predictions_sha256"].startswith("ae1df90d")
    for name in ("rho_geo", "PE"):
        x = s[name]
        assert x["a_pipeline_rung_nearest_the_radius_sampler_draws_above_0.05"] == 26 == s["count_in_verdict_md_section_8_3"]
        assert x["c_stored_medians_interpolated_at_the_radius_above_0.05"] == 26 and x["orbits_where_a_and_c_differ"] == 0
        assert x["a_equals_b_exactly_on_the_48_draws_of_experiment_116"] == 48
        assert x["a_above_0.05_by_band_of_X"] == {"1 to 1.5": 0, "1.5 to 2.5": 0, "2.5 to 4": 8, "4 to 8": 18}


# ---------------------------------------------------------------------------------------------
# selection rules
# ---------------------------------------------------------------------------------------------
def test_walk_stop():
    q = {"in_scope": 2, "linearly_unstable": 1}
    g = ["in_scope", "out_of_scope_other", "in_scope", "in_scope", "linearly_unstable", "in_scope"]
    # no limit: the walk waits for the linearly unstable orbit
    assert RUN.walk_stop(g, q, {}) == (5, {"in_scope": 2, "linearly_unstable": 1})
    # limit 0 (set H): the walk stops at the last in-scope orbit wanted; unstable orbits met before are taken
    assert RUN.walk_stop(g, q, {"linearly_unstable": 0}) == (3, {"in_scope": 2})
    assert RUN.walk_stop(["linearly_unstable"] + g, q, {"linearly_unstable": 0}) == (4, {"linearly_unstable": 1, "in_scope": 2})
    # limit 4 (sets U, L): after the in-scope orbits the walk goes on to candidate 4 and no further
    assert RUN.walk_stop(g, q, {"linearly_unstable": 4}) == (4, {"in_scope": 2})
    assert RUN.walk_stop(g, q, {"linearly_unstable": 10}) == (5, {"in_scope": 2, "linearly_unstable": 1})
    # a limit never cuts the walk for a group without a limit
    assert RUN.walk_stop(g[:2], q, {"linearly_unstable": 1}) == (None, {"in_scope": 1})
    # not reached within the candidates computed so far
    assert RUN.walk_stop(g[:4], q, {})[0] is None
    # the stop does not depend on how many candidates beyond it were computed
    assert all(RUN.walk_stop(g[:n], q, {"linearly_unstable": 4})[0] == 4 for n in (4, 5, 6))
    assert RUN.walk_stop([], {}, {}) == (0, {})
    # quota of at most 16 linearly unstable orbits among those met on the way
    many = ["linearly_unstable"] * 20 + ["in_scope"]
    assert RUN.walk_stop(many, {"in_scope": 1, "linearly_unstable": 16}, {"linearly_unstable": 0}) == (21, {"linearly_unstable": 16, "in_scope": 1})


def test_a_prefilter_on_stored_labels_is_refused(cfg_reh, tmp_path):
    cfg = copy.deepcopy(cfg_reh)
    cfg["sets"]["dev_R4"]["prefilter"] = {"labels_file": "results/labels_rung0/liliao_large__roadmap_case2.jsonl", "verdict": "stable"}
    ctx = {"cfg": cfg, "sc": cfg["sets"]["dev_R4"], "out": tmp_path, "name": "dev_R4", "workers": 1, "frozen": RL.frozen_config(cfg)}
    with pytest.raises(SystemExit) as e:
        RUN.stage_predict(ctx)
    assert "prefilter" in str(e.value) and list(tmp_path.iterdir()) == []


# ---------------------------------------------------------------------------------------------
# the freeze guard, for each of the six sets (decision U4)
# ---------------------------------------------------------------------------------------------
@pytest.mark.parametrize("name", SETS)
def test_every_stage_that_computes_is_refused_before_the_freeze(name, cfg_test, tmp_path):
    if RL.MANIFEST.exists():
        # after the freeze these calls would start stages on test orbits; the test belongs to the time before the freeze
        pytest.skip("a round-3 manifest exists: this test of the time before the freeze no longer applies")
    cfg_file = str(HERE / "config_round3.json")
    for stage in ("predict", "neighbours", "second", "recheck", "tables", "analyse", "all"):
        with pytest.raises(SystemExit) as e:
            RUN.main(["--config", cfg_file, "--set", name, "--stage", stage, "--workers", "1"])
        assert "REFUSED" in str(e.value) and "ROUND3_FREEZE_MANIFEST.txt" in str(e.value), stage
    # the same refusal one level down: the stage functions and the builder of the list
    ctx = {"cfg": cfg_test, "sc": cfg_test["sets"][name], "out": tmp_path, "name": name, "workers": 1, "frozen": RL.frozen_config(cfg_test)}
    for fn in (RUN.stage_predict, RUN.stage_neighbours):
        with pytest.raises(SystemExit) as e:
            fn(ctx)
        assert "REFUSED" in str(e.value)
    with pytest.raises(SystemExit) as e:
        S.build_set(cfg_test, name)
    assert "REFUSED" in str(e.value)
    assert list(tmp_path.iterdir()) == [] and not (ROOT / cfg_test["out_root"]).exists()


def _one_id_of(name, cfg_test):
    """One id of the test list of a set (never printed)."""
    sc = cfg_test["sets"][name]
    if name == "A":
        return S.build_A(sc, write=False)[0][0]["id"]
    if name in ("D", "C2"):
        return S.read_candidate_file(sc)[0][0]["id"]
    return S.generated_entries(sc)[0][0]["id"]


@pytest.mark.parametrize("name", SETS)
def test_second_lock_refuses_an_id_of_a_test_list_whatever_the_config_says(name, cfg_test, cfg_reh, tmp_path):
    """A development-phase config that names an orbit of a test list computes nothing on it."""
    if RL.MANIFEST.exists():
        pytest.skip("a round-3 manifest exists: this test of the time before the freeze no longer applies")
    assert RL.manifest_state()["holds"] is False
    oid = _one_id_of(name, cfg_test)
    with pytest.raises(SystemExit) as e:
        RL.refuse_unfrozen([oid, "lag113-D013"])
    assert "REFUSED" in str(e.value) and oid not in str(e.value)                    # the message names no id
    # the workers' door in stage 1: a rehearsal set that smuggles the id in is stopped before any label
    cfg = copy.deepcopy(cfg_reh)
    if name in ("L", "H", "U"):
        dev = "dev_L" if name == "L" else "dev_H"
        cfg["sets"][dev]["orbit_ids"] = [oid]
        with pytest.raises(SystemExit) as e:
            S.build_set(cfg, dev)
    else:
        dev = {"A": "dev_opened", "D": "dev_R3", "C2": "dev_R4"}[name]
        cfg["sets"][dev]["orbit_ids"] = [oid]
        with pytest.raises(SystemExit) as e:
            S.build_set(cfg, dev)
    assert "REFUSED" in str(e.value) and oid not in str(e.value)


def test_second_lock_details():
    if RL.MANIFEST.exists():
        pytest.skip("a round-3 manifest exists: this test of the time before the freeze no longer applies")
    assert RL.refuse_unfrozen(["lag113-D013", "hier116-D000", "hier114-P0", "lag111-P3"]) == 0      # development orbits
    for oid in ("hpro114-P0", "hpro114-T0007", "hpro114-qi0.3-qo0.5-X4.0", "lag111-T000", "hier114-T0000"):
        with pytest.raises(SystemExit):
            RL.refuse_unfrozen([oid])
        assert S.is_test_or_blind_id(oid)
    assert not S.is_test_or_blind_id("hier114-P0") and not S.is_test_or_blind_id("lag113-D000")
    sc = {"orbit_ids": ["hier116-D000"], "records_from": ["results/114_unseen_family/prograde/pilot_prep.jsonl"],
          "parameters": {"names": ["q_in", "q_out", "X"], "given_keys": ["q_in_m3_over_m2", "q_out_m1_over_pair", "X_nominal_period_ratio"]}}
    with pytest.raises(SystemExit):                                   # a file of the blind family is never opened
        S.development_generated_entries(sc)
    st = RL.manifest_state()
    assert st == {"exists": False, "holds": False, "missing": list(RL.FREEZE_FILES), "differ": []}


def test_manifest_that_holds_opens_the_door(monkeypatch, cfg_test):
    """With a made-up manifest that lists every file with its checksum the guard lets a test id
    through; with one wrong checksum, or one file not listed, it does not. Nothing is computed.
    The made-up file lies in this experiment's results folder under another name (the guard
    reports the manifest relative to the campaign folder) and is removed at the end."""
    # the name holds the process number, so that test runs started at the same time do not meet
    # in one file (finding repairs-R10 of the last check before the freeze)
    m = RL.RESULTS / "dev_checks" / f"made_up_manifest_of_a_test_{os.getpid()}.txt"
    assert not m.exists()
    try:
        m.write_text("\n".join(RL.freeze_lines()) + "\n")
        monkeypatch.setattr(RL, "MANIFEST", m)
        assert RL.manifest_state()["holds"] is True and RL.refuse_unfrozen(["lag111-T000"]) == 1
        info = RL.check_freeze(cfg_test)
        assert info["n_files"] == len(RL.FREEZE_FILES) and info["phase"] == "test"
        lines = RL.freeze_lines()
        lines[0] = "0" * 64 + "  " + lines[0].split("  ", 1)[1]
        m.write_text("\n".join(lines) + "\n")
        assert RL.manifest_state()["holds"] is False
        with pytest.raises(SystemExit):
            RL.refuse_unfrozen(["lag111-T000"])
        with pytest.raises(SystemExit):
            RL.check_freeze(cfg_test)
        m.write_text("\n".join(RL.freeze_lines()[1:]) + "\n")              # a file of the list is not in the manifest
        with pytest.raises(SystemExit):
            RL.check_freeze(cfg_test)
        # a line that is not "<SHA-256><two spaces><path>" is a refusal, not a Python error
        # (findings testpath-TP-9 and repairs-R13 of the last check before the freeze)
        for bad_line in ("# a comment", "one line without two spaces", "0" * 63 + "  PROTOCOL_ROUND3.md", RL.freeze_lines()[0]):
            m.write_text(bad_line + "\n" + "\n".join(RL.freeze_lines()) + "\n")
            st = RL.manifest_state()
            assert st["holds"] is False and st["malformed_lines"] == 1, bad_line[:20]
            with pytest.raises(SystemExit) as e:
                RL.check_freeze(cfg_test)
            assert "REFUSED" in str(e.value) and "do not have the form" in str(e.value)
            with pytest.raises(SystemExit):
                RL.refuse_unfrozen(["lag111-T000"])
        m.write_text("\n".join(RL.freeze_lines()) + "\n\n")                # an empty line is passed over
        assert RL.manifest_state()["holds"] is True
    finally:
        if m.exists():
            m.unlink()
    assert not m.exists()


def test_freeze_list_holds_what_the_generated_sets_need():
    for f in ("experiments/110_round3_test/r3_caps.py", "experiments/111_lagrange_rehearsal/lagrange_family.py",
              "experiments/114_unseen_family/unseen_family.py", "experiments/114_unseen_family/unseen_family_pro.py",
              "results/114_unseen_family/test_list_records.json", "results/114_unseen_family/prograde/test_list_records.json",
              "results/113_lagrange_dev/dev_exclusion_list.json", "results/116_hier_dev/dev_exclusion_list.json",
              "results/110_round3_test/sets/C3_radii.json", "experiments/110_round3_test/config_round3.json"):
        assert f in RL.FREEZE_FILES and (ROOT / f).exists(), f
    assert "results/labels_rung0/liliao_large__roadmap_case2.jsonl" not in RL.FREEZE_FILES      # no prefilter any more
    assert len(set(RL.FREEZE_FILES)) == len(RL.FREEZE_FILES)
    for f in ("test_r3_ext.py", "test_r3_pipeline.py", "r3_dev_checks.py", "r3_cost.py", "config_rehearsal.json"):
        assert f"experiments/110_round3_test/{f}" not in RL.FREEZE_FILES


# ---------------------------------------------------------------------------------------------
# the labeller on the opened family (decision U5)
# ---------------------------------------------------------------------------------------------
def test_label_direct_equals_the_labeller_on_a_record_it_accepts():
    from rfi import labels
    p = RL.read_jsonl(R4 / "prep.jsonl")[0]
    a = labels.label_record(p["work"], max_rung=0, tol_pair=(1e-15, 1e-18))
    b = W.label_direct(p["work"], tol_pair=(1e-15, 1e-18))
    drop = ("seconds", "cpu_seconds")
    strip = lambda d: json.dumps({k: [{kk: vv for kk, vv in r.items() if kk not in drop} for r in v] if k == "runs" else v
                                  for k, v in d.items() if k not in drop}, sort_keys=True, default=str)
    assert strip(a) == strip(b) and a["verdict"] == "stable"
    import run_regular_test as rrt
    fr = RL.frozen_config(json.loads((HERE / "config_round3.json").read_text()))
    assert fr["labels"]["max_rung"] == 0
    lab = W.label_direct_work({"id": p["id"], "rec": p["work"], "cfg": fr["labels"]})
    old = rrt.label_work({"id": p["id"], "rec": p["work"], "cfg": fr["labels"]})
    assert {k: v for k, v in lab.items() if k not in ("seconds", "cpu_seconds", "label_source")} == \
        {k: v for k, v in old.items() if k not in ("seconds", "cpu_seconds")}


def test_label_direct_on_development_orbits_of_the_opened_family():
    """Two orbits that opening 1 sampled (development data): one linearly stable, one linearly
    unstable. The frozen function refuses them (code `sealed`); the rung-0 functions called one by
    one give the verdict and the margin that opening 1 stored."""
    from rfi import labels
    from rfi_r3 import catalog_round3 as cat3
    sample = json.loads((RUN080 / "sample.json").read_text())["sample"]
    stored = cat3.opened_family_labels()
    prep = {r["id"]: r for r in RL.read_jsonl(RUN080 / "prep.jsonl")}
    banned = S.test_candidate_ids()
    for stratum, verdict in (("st4", "stable"), ("un4", "unstable")):
        oid = next(s["id"] for s in sample if s["stratum"] == stratum and s["id"] in prep)
        assert oid not in banned and RL.refuse_unfrozen([oid]) == 0
        work = prep[oid]["work"]
        assert labels.label_record(work, max_rung=0)["verdict"] == "sealed"
        lab = W.label_direct(work)
        assert lab["verdict"] == verdict == stored[oid]["verdict"]
        if (prep[oid].get("refine") or {}).get("accepted") is False:        # the state used is the catalogue state
            assert lab["margin"] == pytest.approx(stored[oid]["margin"], rel=1e-9)


# ---------------------------------------------------------------------------------------------
# the second measurement of set U: rungs around the fall
# ---------------------------------------------------------------------------------------------
def test_fall_and_rungs():
    assert T.fall_of([1, 1, 0.95, 0.6, 0.2, 0.05, 0]) == (2, 5) and T.fall_of([0.5, 0.2, 0.0]) is None
    assert T.fall_of([1, 1, 1, 0.7]) is None and T.fall_of([1, 0.8, 1.0, 0.0]) == (0, 3)
    ladder = [1e-3, 3e-3, 1e-2, 3e-2, 1e-1, 3e-1, 1.0]
    curve = [{"rho_index": j, "share_v2": s} for j, s in enumerate([1, 1, 0.95, 0.6, 0.2, 0.05, 0])]
    assert T.rungs_around_fall(curve, 0.04, ladder) == [1, 2, 3, 4, 5, 6]
    curve = [{"rho_index": j, "share_v2": s} for j, s in enumerate([1, 1, 1, 1, 1, 0.6, 0.2])]      # no fall inside the ladder
    assert T.rungs_around_fall(curve, 0.4, ladder) == [5, 6]
    curve = [{"rho_index": j, "share_v2": s} for j, s in enumerate([1, 0.0, 0, 0, 0, 0, 0])]
    assert T.rungs_around_fall(curve, 2e-3, ladder) == [0, 1, 2]


def test_rungs_around_fall_equal_experiment_116(cfg_test):
    """The eight development orbits that experiment 116 followed for 8,000 periods: the rule of the
    pipeline picks the rungs that experiment 116 stored, from the stored share curves."""
    plan = {o["id"]: o["rungs"] for o in json.loads((ROOT / "results/116_hier_dev/dev_horizon.json").read_text())["orbits"]}
    cur = pd.read_csv(J118 / "hier_share_curves.csv")
    ladder = cfg_test["sets"]["H"]["rho_ladder"]
    assert len(plan) == 8
    for oid, rungs in plan.items():
        g = cur[cur["id"] == oid].sort_values("rho_index")
        curve = [{"rho_index": int(j), "rho": float(r), "share_v2": float(s)} for j, r, s in zip(g["rho_index"], g["rho"], g["share"])]
        r50, _ = T.rho50_coded([c["rho"] for c in curve], [c["share_v2"] for c in curve])
        assert T.rungs_around_fall(curve, r50, ladder) == rungs


# ---------------------------------------------------------------------------------------------
# the rehearsal of the sets L, H and of the code path of U
# ---------------------------------------------------------------------------------------------
def _reh(name):
    d = REH / name
    if not (d / "orbit_table.csv").exists():
        pytest.skip("run the rehearsal first (README section 5)")
    return d


def test_rehearsal_sets_are_development_orbits(cfg_reh):
    banned = S.test_candidate_ids()
    for name in ("dev_L", "dev_H", "dev_U"):
        sc = cfg_reh["sets"][name]
        entries, recs, info = S.development_generated_entries(sc)
        assert [e["id"] for e in entries] == sc["orbit_ids"] and not any(S.is_test_or_blind_id(e["id"]) for e in entries)
        assert not ({e["id"] for e in entries} & banned) and RL.refuse_unfrozen([e["id"] for e in entries]) == 0
        assert all("hpro" not in f and "prograde" not in f for f in sc["records_from"])
    ids = {i for n in ("dev_L", "dev_H", "dev_U") for i in cfg_reh["sets"][n]["orbit_ids"]}
    ex = {r[0] for f in ("results/113_lagrange_dev/dev_exclusion_list.json", "results/116_hier_dev/dev_exclusion_list.json")
          for r in json.loads((ROOT / f).read_text())["orbits"]}
    assert ids <= ex                                              # every rehearsal orbit is on an exclusion list of the test


def test_rehearsal_selection_rules():
    sel = json.loads((_reh("dev_L") / "selection.json").read_text())
    assert sel["n_walked"] == 7 and sel["n_candidates"] == 8 and sel["complete"] is True and sel["exhausted"] is False
    assert sel["selected_by_group"] == {"linearly_unstable": 1, "in_scope": 5}
    assert sel["counted_not_measured"]["linearly_unstable_not_taken_no_quota_or_quota_full"] == 1
    assert sel["candidates_computed_beyond_the_stop_because_of_the_pool_size"] == 1
    assert [e["selected"] for e in sel["entries"]] == [True, False, True, True, True, True, True]
    sel = json.loads((_reh("dev_H") / "selection.json").read_text())          # the walk does not wait for linearly unstable orbits
    assert sel["n_walked"] == 6 and sel["selected_by_group"] == {"in_scope": 5, "linearly_unstable": 1}
    assert sel["quota_state"]["linearly_unstable"] == {"wanted": 16, "taken": 1, "full": False, "search_limit": 0}
    assert sel["complete"] is True
    sel = json.loads((_reh("dev_U") / "selection.json").read_text())          # the search limit ends the walk at candidate 5
    assert sel["n_walked"] == 5 and sel["selected_by_group"] == {"in_scope": 3, "linearly_unstable": 1}
    assert sel["quota_state"]["linearly_unstable"] == {"wanted": 2, "taken": 1, "full": False, "search_limit": 5}
    assert sel["counted_not_measured"]["in_scope_not_taken_quota_full"] == 1 and sel["complete"] is True
    assert [e["group"] for e in sel["entries"]] == ["in_scope", "linearly_unstable", "in_scope", "in_scope", "in_scope"]
    assert [e["second_measurement"] is not None for e in sel["entries"]] == [True, False, True, False, False]
    assert sel["second_measurement"] == {"groups": ["in_scope"], "first_n": 2, "rungs": "around_the_fall", "orbits": 2}


def test_rehearsal_predictions_and_strata(radii118):
    n = 0
    for name, set118 in (("dev_L", "lagrange_all"), ("dev_H", "hier114"), ("dev_U", "hier114")):
        d = _reh(name)
        pred = pd.read_csv(d / "predictions.csv")
        assert (pred["primary_name"].dropna() == "PE").all()
        for _, p in pred.iterrows():
            if p["linearly_stable"] != 1:
                assert p["prediction_kind"] == "not_regular" and all(p[c] == 0.0 for c in P.RADIUS_COLUMNS if c in pred)
                continue
            ref = radii118.loc[(set118, p["orbit_id"])]
            for col in ("rho_geo", "E_perp", "PE", "PN", "rho_S2", "PEN", "cap_E", "cap_N", "N3", "rho_cov_c", "rho_cov_c_PE"):
                assert p[col] == pytest.approx(ref[col], rel=1e-9), (name, col)
            assert p["P"] == p["PE"] and p["in_scope"] == 1 and p["km_agree"] == 1
            n += 1
    assert n == 5 + 5 + 3
    L = pd.read_csv(_reh("dev_L") / "predictions.csv").set_index("orbit_id")
    assert L.loc["lag113-D019", "beta_band"] == "0.08 to 0.12" and L.loc["lag113-D013", "beta_band"] == "rest"
    assert L.loc["lag113-D019", "PE_binds"] == 1 and "large_displacement" not in L.columns
    assert L["C3"].dropna().isin([0.0, L["C3"].max()]).all()
    H = pd.read_csv(_reh("dev_H") / "predictions.csv").set_index("orbit_id")
    assert list(H.loc[["hier116-D000", "hier116-D001", "hier116-D002", "hier116-D003", "hier116-D004"], "X_band"]) == \
        ["2.5 to 4", "4 to 8", "4 to 8", "4 to 8", "1.5 to 2.5"]
    assert list(H.loc[["hier116-D001", "hier116-D002", "hier116-D003", "hier116-D004"], "large_displacement"]) == [1, 1, 1, 0]
    U = pd.read_csv(_reh("dev_U") / "predictions.csv").set_index("orbit_id")
    assert list(U.loc[["hier116-D037", "hier116-D036", "hier116-D028"], "X_band"]) == ["outside", "4 to 5.5", "outside"]
    assert U.loc["hier116-D036", "PE_binds"] == 1 and list(U["second_measurement"]) == [1, 0, 1, 0]


def test_rehearsal_against_stored_runs():
    f = REH / "rehearsal_check.json"
    if not f.exists():
        pytest.skip("run r3_dev_checks.py rehearsal first")
    s = json.loads(f.read_text())
    assert s["predictions_equal_experiment_118_to_1e-9"] is True and s["predictions_equal_experiment_106_to_1e-9"] is True
    want = {"dev_L": (6, 6 * 13 * 32), "dev_H": (6, 6 * 22 * 32), "dev_U": (4, 4 * 22 * 32)}
    for name, (n_orb, n_rec) in want.items():
        x = s["sets"][name]
        assert x["orbits"] == n_orb == x["orbit_table_complete"] and x["neighbour_records"] == n_rec
        assert x["neighbour_records_with_a_stored_twin"] == n_rec == x["of_them_equal_field_for_field_except_timing_id_and_linear"]
        assert x["linear_excursions_compared_with_the_stored_value_of_the_same_horizon"] == x["of_them_equal_linear"] > n_rec // 4
        assert x["reference_state_and_twist_equal_the_stored_prep_rows"] == f"{n_orb} of {n_orb}"
        n_stable = sum(v for k, v in x["groups"].items() if k != "linearly_unstable")
        assert x["rho50_equal_the_stored_radius_of_experiment_118"] == f"{n_stable} of {n_stable}"
        assert x["recheck"]["neighbours_matched"] == n_rec // 8 and x["recheck"]["changes_between_regular_and_not"] == 0
    u = s["sets"]["dev_U"]
    assert u["second_measurement_rungs_equal_those_of_experiment_116"] == "2 of 2"
    assert u["long_records"] == (6 + 7) * 32 == u["long_records_with_a_stored_twin"] == u["of_them_equal"]
    assert u["second_measurement"] == {"orbits": 2, "complete": 2, "labels_at_the_main_horizon_compared": 416,
                                       "labels_at_the_main_horizon_equal": 416}


def test_rehearsal_tables_of_the_second_measurement():
    d = _reh("dev_U")
    t = pd.read_csv(d / "orbit_table.csv").set_index("orbit_id")
    plan = json.loads((d / "second_plan.json").read_text())
    assert plan["rule"] == "around_the_fall" and set(plan["orbits"]) == {"hier116-D037", "hier116-D036"}
    assert plan["orbits"]["hier116-D037"]["rungs"] == [12, 13, 14, 15, 16, 17]
    assert t.loc["hier116-D037", "rungs_long"] == "12 13 14 15 16 17" and t.loc["hier116-D037", "complete_long"] == 1
    ref = {o["id"]: o for o in json.loads((ROOT / "results/116_hier_dev/dev_horizon.json").read_text())["orbits"]}
    for oid in plan["orbits"]:
        assert t.loc[oid, "rho50_v2_long"] == pytest.approx(ref[oid]["rho50_8000"], rel=1e-12)
        assert t.loc[oid, "rho50_v2_long_half"] == pytest.approx(ref[oid]["rho50_4000"], rel=1e-12)
        assert t.loc[oid, "rho50_v2_final_on_long_rungs"] == pytest.approx(ref[oid]["rho50_2000"], rel=1e-12)
    assert np.isnan(t.loc["hier116-D028", "rho50_v2_long"])
    c = pd.read_csv(d / "share_curves.csv")
    assert set(c["which"]) == {"final", "half", "long", "long_half"} and "level_shift_median" in c.columns
    assert len(c[(c["which"] == "long") & (c["orbit_id"] == "hier116-D036")]) == 7
    assert (c[c["which"] == "final"].groupby("orbit_id")["rho"].count() == 22).all() and (c["n"] == 32).all()
    long = RL.read_jsonl(d / "neighbours_long.jsonl")
    assert all(set(r["horizons"]) == {"2000", "4000", "8000"} for r in long)


def test_rehearsal_orbit_tables_hold_the_columns_of_the_hand_over():
    for name, extra in (("dev_L", {"beta", "q", "e", "beta_band"}), ("dev_H", {"q_in", "q_out", "X", "X_band", "large_displacement"}),
                        ("dev_U", {"q_in", "q_out", "X", "X_band", "large_displacement", "rho50_v2_long", "rungs_long"})):
        t = pd.read_csv(_reh(name) / "orbit_table.csv")
        assert {"orbit_id", "set", "group", "verdict", "linearly_stable", "in_scope", "P", "PE", "PN", "PEN", "C3", "E_perp", "cap_E",
                "cap_N", "N3", "h3_max", "PE_binds", "PN_binds", "rho_geo", "rho_S2", "rho_cov_c", "rho_cov_c_PE", "rho_self", "aLb",
                "rho_geo_dense", "P_dense", "P_abstains", "P_infinite", "km_agree", "m1", "m2", "m3", "rho50_v2_final",
                "rho50_code_v2_final", "complete"} | extra <= set(t.columns), name
        assert t["complete"].eq(1).all()
        assert os.path.getmtime(_reh(name) / "predictions.sha256") <= os.path.getmtime(_reh(name) / "neighbours.jsonl")
