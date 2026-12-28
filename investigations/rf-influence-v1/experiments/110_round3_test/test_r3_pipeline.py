"""Tests of experiment 110, the round-3 test pipeline. DEVELOPMENT PHASE; nothing is frozen.
Updated 26 December 2026 to the decisions of LOGBOOK.md entry 17 and to the coordinator's decisions
U1 to U7; the tests of what those decisions add are in test_r3_ext.py.

Run from the campaign folder (about 1.5 minutes, one process):
    .env/bin/python -m pytest experiments/110_round3_test/test_r3_pipeline.py -q -p no:cacheprovider

Every orbit that a test computes on is a DEVELOPMENT orbit (a row of
results/104_dev_master/dev_orbits.parquet, or one of the 276 linearly unstable orbits that opening 1
sampled). No orbit of a test set is prepared, predicted or measured. The candidate lists of the
test sets are read for ids and compared by counts and checksums; no id is printed, and assertions
on them compare numbers so that a failure prints no id either. RFI_UNSEAL_LOCKBOX is never set.

Three groups of tests read stored outputs and are skipped when those are missing:
    results/110_round3_test/dev_checks/predict_check.csv         (r3_dev_checks.py predict)
    results/110_round3_test/dev_checks/tables_check_summary.json (r3_dev_checks.py tables)
    results/110_round3_test/rehearsal_dev_v4/                    (the rehearsal run and r3_dev_checks.py rehearsal)
"""
from __future__ import annotations

import copy
import hashlib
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
import r3_predict as P  # noqa: E402
import r3_run as RUN  # noqa: E402
import r3_sets as S  # noqa: E402
import r3_tables as T  # noqa: E402
import r3_workers as W  # noqa: E402

DEV = RL.RESULTS / "dev_checks"
REH = RL.RESULTS / "rehearsal_dev_v4"
CATALOGUE_REHEARSAL = ("dev_opened", "dev_R4", "dev_R3")
GEO = ROOT / "results" / "105_refine_geometry"
JUDGE = ROOT / "results" / "106_refine_judge"
R4 = ROOT / "results" / "090_replication" / "R4"
R3 = ROOT / "results" / "090_replication" / "R3"
RUN080 = ROOT / "results" / "080_lockbox" / "liliao_large__nonhier135445"


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def cfg_test():
    return json.loads((HERE / "config_round3.json").read_text())


@pytest.fixture(scope="module")
def cfg_reh():
    return json.loads((HERE / "config_rehearsal.json").read_text())


@pytest.fixture(scope="module")
def master():
    df = pd.read_parquet(S.MASTER)
    assert len(df) == 441
    return df


@pytest.fixture(scope="module")
def judge():
    return pd.read_csv(JUDGE / "predictions.csv").set_index(["set", "orbit_id"])


def _prep(folder, oid):
    for r in RL.read_jsonl(folder / "prep.jsonl"):
        if r["id"] == oid:
            return r
    raise KeyError("prep row not found")


def _twist(row):
    return ((row["omega_1"], row["omega_2"]), (int(row["sigma_1"]), int(row["sigma_2"])),
            np.array([[row["tau_11"], row["tau_12"]], [row["tau_21"], row["tau_22"]]]), float(row["U"]))


# ---------------------------------------------------------------------------------------------
# configs
# ---------------------------------------------------------------------------------------------
def test_unseal_variable_is_unset_and_never_set_in_the_folder():
    assert not os.environ.get("RFI_UNSEAL_LOCKBOX")
    for f in sorted(HERE.glob("r3_*.py")):
        if f.name == "r3_analyse.py":           # the statistics agent's file has its own test
            continue
        src = f.read_text()
        assert 'environ["RFI_UNSEAL_LOCKBOX"]' not in src and "RFI_UNSEAL_LOCKBOX=" not in src, f.name


def test_registered_blocks_are_the_same_in_both_configs(cfg_test, cfg_reh):
    for k in ("frozen_config", "label", "rho50", "scope", "candidates", "strata", "recheck_tol"):
        assert cfg_test[k] == cfg_reh[k], k
    assert cfg_test["phase"] == "test" and cfg_reh["phase"] == "development_rehearsal"


def test_config_numbers_equal_the_code(cfg_test, cfg_reh):
    RUN.check_numbers(cfg_test)
    RUN.check_numbers(cfg_reh)
    bad = copy.deepcopy(cfg_test)
    bad["candidates"]["comparator_C2_rho_geo"]["f3"] = 0.6
    with pytest.raises(SystemExit):
        RUN.check_numbers(bad)
    bad = copy.deepcopy(cfg_test)
    bad["candidates"]["primary_P"]["C_E"] = 1.5
    with pytest.raises(SystemExit):
        RUN.check_numbers(bad)
    bad = copy.deepcopy(cfg_test)
    bad["candidates"]["primary_P"]["name"] = "PN"
    with pytest.raises(SystemExit):
        RUN.check_numbers(bad)
    bad = copy.deepcopy(cfg_test)
    bad["label"]["c_linear"] = 10.0
    with pytest.raises(SystemExit):
        T.check_label_numbers(bad)


def test_numbers_of_decision_4(cfg_test):
    s = cfg_test["sets"]
    nine = [1e-5, 3e-5, 1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1]
    a = s["A"]
    assert a["rho_ladder"] == nine and a["n_neighbours"] == 32 and a["horizon"] == {"n_periods": 2000, "mid": 1000}
    assert sum(a["orbits_per_stratum"].values()) == 223 == a["expected"]["n_orbits"]
    assert sum(v for k, v in a["orbits_per_stratum"].items() if k.startswith("st")) == 143
    assert sum(v for k, v in a["orbits_per_stratum"].items() if k.startswith("un")) == 80
    assert a["candidates_sha256"] == "10db76bfb220966028bfd4faa89eeb5d19126fdd0dacb934edea0670300cc8cb"
    d = s["D"]
    assert d["rho_ladder"] == [0.01, 0.018, 0.03, 0.056, 0.1, 0.178, 0.3, 0.56] and d["n_neighbours"] == 32
    assert d["quota"] == {"in_scope": 96, "short_horizon": 32} and d["horizon"]["n_periods"] == 2000
    assert d["second_measurement"]["n_periods"] == 8000 and d["second_measurement"]["groups"] == ["short_horizon"]
    c2 = s["C2"]
    assert c2["quota"] == {"in_scope": 96} and c2["draw"]["seed"] == 20261229
    assert c2["draw"]["stream_text"] == "liliao_large/roadmap_case2:round3"
    assert c2["rho_ladder"] == nine and c2["n_neighbours"] == 32 and "prefilter" not in c2       # decision U5
    assert s["L"]["generator"]["module"] == "experiments/111_lagrange_rehearsal/lagrange_family.py"
    assert s["L"]["generator"]["function"] == "test_list"
    sc = cfg_test["scope"]
    assert (sc["min_angle_distance_from_0_and_half"], sc["min_turns_in_horizon"], sc["max_line_order"]) == (0.003, 20, 4)
    p = cfg_test["candidates"]["comparator_C2_rho_geo"]
    assert (p["f1_f2"], p["f3"], p["f4"], p["n_directions"], p["direction_seed"], p["phase_step"], p["share"]) == \
        (0.25, 0.5, 1.0, 128, [20261228, 1], 2, 0.5)
    assert cfg_test["candidates"]["primary_P"]["name"] == "PE" and cfg_test["candidates"]["primary_P"]["C_E"] == 1.41
    assert cfg_test["label"]["c_linear"] == 3.0 and cfg_test["label"]["g_growth"] == 3.0


def test_frozen_config_is_read_with_its_checksum(cfg_test):
    fr = RL.frozen_config(cfg_test)
    assert fr["o3"]["run"]["tol"] == 1e-18 and fr["o3"]["run"]["base_seed"] == 20261224
    bad = copy.deepcopy(cfg_test)
    bad["frozen_config"]["sha256"] = "0" * 64
    with pytest.raises(SystemExit):
        RL.frozen_config(bad)
    run = RL.run_cfg_for(fr, 8000, 4000)
    assert run["n_periods"] == 8000 and run["horizons"] == [4000, 8000] and run["tol"] == 1e-18
    assert fr["o3"]["run"]["n_periods"] == 2000          # the frozen object itself is not changed


def test_first_freeze_files_are_untouched():
    st = RL.first_freeze_state()
    assert st["n_files"] == 36
    assert st["differ"] == ["PROTOCOL.md"]              # it carries the amendments (LOGBOOK.md entry 11)


# ---------------------------------------------------------------------------------------------
# the freeze guard and the order of operations
# ---------------------------------------------------------------------------------------------
def test_test_phase_is_refused_without_a_manifest(cfg_test):
    if RL.MANIFEST.exists():
        # after the freeze this test would start stage 1 on test orbits; it is a test of the time before the freeze
        pytest.skip("a round-3 manifest exists: this test of the time before the freeze no longer applies")
    with pytest.raises(SystemExit) as e:
        RL.check_freeze(cfg_test)
    assert "REFUSED" in str(e.value)
    assert RL.MANIFEST == ROOT / "ROUND3_FREEZE_MANIFEST.txt"
    for name in ("A", "D", "C2", "L", "H", "U"):
        with pytest.raises(SystemExit) as e:
            RUN.main(["--config", str(HERE / "config_round3.json"), "--set", name, "--stage", "predict", "--workers", "1"])
        assert "REFUSED" in str(e.value) and "ROUND3_FREEZE_MANIFEST.txt" in str(e.value)
    assert not (ROOT / cfg_test["out_root"]).exists()          # nothing was created for a test set


def test_build_set_keeps_phases_apart(cfg_test, cfg_reh):
    mixed = copy.deepcopy(cfg_reh)
    mixed["sets"]["A"] = cfg_test["sets"]["A"]
    with pytest.raises(SystemExit):
        S.build_set(mixed, "A")
    mixed = copy.deepcopy(cfg_test)
    mixed["sets"]["dev_R4"] = cfg_reh["sets"]["dev_R4"]
    with pytest.raises(SystemExit):
        S.build_set(mixed, "dev_R4")


def _made_up_run_folder(d):
    """A folder with made-up predictions, selection and preparation rows, and their checksum file."""
    (d / "predictions.csv").write_text("orbit_id,mu\nx,1.0\ny,1.0\n")
    (d / "selection.json").write_text(json.dumps({"entries": [{"id": "x", "selected": True}, {"id": "w", "selected": False},
                                                              {"id": "y", "selected": True}]}) + "\n")
    (d / "prep.jsonl").write_text("".join(json.dumps({"id": i, "status": "ok", "orb": {"state0": [k, 2.0], "ell": 1.0}, "cpu_prep": 0.1 * k}) + "\n"
                                          for k, i in enumerate(("x", "w", "y"))))
    sha = {f: hashlib.sha256((d / f).read_bytes()).hexdigest() for f in ("predictions.csv", "selection.json")}
    sha["prep_rows_of_selected_orbits"] = RL.prep_digest(d)
    (d / "predictions.sha256").write_text("".join(f"{sha[k]}  {k}\n" for k in RL.SEALED_NAMES) + "# written before\n")
    return sha


def test_neighbour_stage_needs_fixed_predictions(tmp_path):
    with pytest.raises(SystemExit):
        RUN.check_predictions_fixed(tmp_path)
    sha = _made_up_run_folder(tmp_path)
    got = RUN.check_predictions_fixed(tmp_path)
    assert got["predictions.csv"] == sha["predictions.csv"] and got["seal"] == RL.seal_of(sha) and len(got["seal"]) == 64
    assert RUN.check_predictions_fixed(tmp_path, got["seal"])["seal"] == got["seal"]
    with pytest.raises(SystemExit) as e:                                  # another seal than the one logged
        RUN.check_predictions_fixed(tmp_path, "0" * 64)
    assert "seal" in str(e.value)
    # the digest of the preparation rows covers the selected orbits only, in selection order, and no timing field
    rows = RL.read_jsonl(tmp_path / "prep.jsonl")
    (tmp_path / "prep.jsonl").write_text("".join(json.dumps(dict(r, cpu_prep=9.9) if r["id"] != "w" else dict(r, orb={"other": 1})) + "\n" for r in rows))
    assert RUN.check_predictions_fixed(tmp_path)["seal"] == got["seal"]
    (tmp_path / "prep.jsonl").write_text("".join(json.dumps(dict(r, orb=dict(r["orb"], ell=1.0000001)) if r["id"] == "y" else r) + "\n" for r in rows))
    with pytest.raises(SystemExit) as e:                                  # the reference state of a selected orbit was changed
        RUN.check_predictions_fixed(tmp_path)
    assert "preparation rows" in str(e.value)
    (tmp_path / "prep.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    (tmp_path / "predictions.csv").write_text("orbit_id,mu\nx,2.0\ny,1.0\n")
    with pytest.raises(SystemExit):
        RUN.check_predictions_fixed(tmp_path)
    # a checksum file of the earlier form (two lines) is not accepted
    _made_up_run_folder(tmp_path)
    two = "\n".join((tmp_path / "predictions.sha256").read_text().splitlines()[:2]) + "\n"
    (tmp_path / "predictions.sha256").write_text(two)
    with pytest.raises(SystemExit):
        RUN.check_predictions_fixed(tmp_path)


def test_freeze_file_list():
    missing = [f for f in RL.FREEZE_FILES if not (ROOT / f).exists()]
    assert missing == [], missing
    assert "experiments/110_round3_test/r3_dev_checks.py" not in RL.FREEZE_FILES       # development only
    lines = RL.freeze_lines()
    assert len(lines) == len(RL.FREEZE_FILES) and all(len(ln.split("  ", 1)[0]) == 64 for ln in lines)


# ---------------------------------------------------------------------------------------------
# candidates: the copy against the original of experiment 106
# ---------------------------------------------------------------------------------------------
def test_candidate_functions_equal_the_originals(master):
    C0 = _load(ROOT / "experiments" / "106_refine_judge" / "candidates.py", "candidates_106_original")
    for name in ("ORDER_CAP", "SHARE", "ALB_LOG10_A", "ALB_B", "COV_SEED", "COV_NDIR", "COV_C_TUNED", "GEO_SEED",
                 "GEO_NDIR", "GEO_PHASE_STEP", "GEO_F12", "GEO_F3", "GEO_F4"):
        assert getattr(C, name) == getattr(C0, name), name
    assert C.resonance_vectors() == C0.resonance_vectors() and len(C.resonance_vectors()) == 20
    prim = pd.read_csv(GEO / "primitive.csv").set_index(["set", "orbit_id"])
    sens = pd.read_csv(JUDGE / "design_sensitivity.csv").set_index(["set", "orbit_id"])
    rows = pd.concat([master[master["set"] == s].iloc[[0, 7, 19]] for s in ("opened", "R4", "R3", "pilot2", "R2b")])
    n = 0
    for _, r in rows.iterrows():
        om, sg, tau, U = _twist(r)
        z = np.load(GEO / "cmodes" / f"{r['set']}__{RL.safe_name(r['orbit_id'])}.npz")
        c, w = z["c"], z["w"]
        K = int(prim.loc[(r["set"], r["orbit_id"]), "prim_mult"])
        m = (int(prim.loc[(r["set"], r["orbit_id"]), "m_1"]), int(prim.loc[(r["set"], r["orbit_id"]), "m_2"]))
        kap, L = float(r["kappa_exact"]), float(r["L"])
        assert C.rho_S2(om, sg, tau, U, kap) == C0.rho_S2(om, sg, tau, U, kap)
        assert C.rho_self(om, sg, tau, U, kap) == C0.rho_self(om, sg, tau, U, kap)
        assert C.rho_aLb(L) == C0.rho_aLb(L)
        assert C.rho_cov(om, sg, tau, c, w, 1.0) == C0.rho_cov(om, sg, tau, c, w, 1.0)
        assert C.rho_geo(om, sg, tau, U, c, w, K, m) == C0.rho_geo(om, sg, tau, U, c, w, K, m)
        assert C.rho_geo(om, sg, tau, U, c, w, 1, (0, 0)) == C0.rho_geo(om, sg, tau, U, c, w, 1, (0, 0))
        assert C.rho_geo(om, sg, tau, U, c, w, K, m, 1.0, 1.0, 1.0) == C0.rho_geo(om, sg, tau, U, c, w, K, m, 1.0, 1.0, 1.0)
        assert C.primitive_lines(om, K, m) == C0.primitive_lines(om, K, m)
        assert C.sits_on_a_line(om, K, m) == C0.sits_on_a_line(om, K, m)
        assert C.twist_reach(om, sg, tau, U) == C0.twist_reach(om, sg, tau, U)
        dense = C.rho_geo(om, sg, tau, U, c, w, K, m, seed=C.COV_SEED, ndir=C.COV_NDIR, phase_step=1)
        assert abs(dense / sens.loc[(r["set"], r["orbit_id"]), "geo_512dir_all_phases"] - 1) < 1e-9
        n += 1
    assert n == 15


def test_candidate_undefined_cases():
    om, sg, tau, U = (0.1, 0.3), (1, 1), np.array([[1.0, 0.2], [0.2, 2.0]]), 2.0
    assert math.isnan(C.rho_S2(om, (1, 0), tau, U, 1.0)) and math.isnan(C.rho_S2(om, sg, tau, -1.0, 1.0))
    assert math.isnan(C.rho_aLb(-1.0)) and math.isnan(C.rho_aLb(math.nan))
    c = np.zeros((8, 2, 4), dtype=complex)
    assert C.rho_geo(om, sg, tau, U, c, np.ones(8)) == math.inf           # no ray reaches a line
    assert math.isnan(C.rho_geo((math.nan, 0.3), sg, tau, U, c, np.ones(8)))
    assert C.sits_on_a_line((0.25, 0.3)) and not C.sits_on_a_line((0.2501, 0.3))
    assert C.predict_regular(1e-3, 1e-2) == 1 and C.predict_regular(1e-1, 1e-2) == 0
    assert C.predict_regular(1e-3, 1e-2, linearly_stable=False) == 0 and C.predict_regular(1e-3, math.nan) is None


# ---------------------------------------------------------------------------------------------
# predictions
# ---------------------------------------------------------------------------------------------
def test_scope_flags():
    f = P.scope_flags(True, True, (0.05, 0.30), 1, (0, 0), 2000)
    assert f["in_scope"] == 1 and f["out_of_scope_only_turns"] == 0 and f["turns_min"] == pytest.approx(100.0)
    f = P.scope_flags(True, True, (0.008, 0.30), 1, (0, 0), 2000)           # 16 turns
    assert f["in_scope"] == 0 and f["out_of_scope_only_turns"] == 1 and f["scope_angle_margin"] == 1
    assert P.scope_flags(True, True, (0.008, 0.30), 1, (0, 0), 8000)["in_scope"] == 1
    f = P.scope_flags(True, True, (0.002, 0.30), 1, (0, 0), 2000)           # nearer than 0.003 to 0
    assert f["in_scope"] == 0 and f["out_of_scope_only_turns"] == 0 and f["scope_angle_margin"] == 0
    f = P.scope_flags(True, True, (0.05, 0.4985), 1, (0, 0), 2000)          # nearer than 0.003 to 1/2
    assert f["scope_angle_margin"] == 0 and f["in_scope"] == 0
    f = P.scope_flags(True, True, (0.05, 0.497), 1, (0, 0), 2000)
    assert f["scope_angle_margin"] == 1 and f["in_scope"] == 1
    f = P.scope_flags(True, True, (0.25, 0.30), 1, (0, 0), 2000)            # 4 x 0.25 = 1: on a line of order 4
    assert f["scope_off_line"] == 0 and f["in_scope"] == 0 and f["out_of_scope_only_turns"] == 0
    assert P.scope_flags(False, True, (0.05, 0.30), 1, (0, 0), 2000)["in_scope"] == 0
    assert P.scope_flags(True, False, None, None, None, 2000)["in_scope"] == 0
    f = P.scope_flags(True, True, (0.05, 0.30), None, None, 2000)           # K and m not agreed, no reading given
    assert f["scope_off_line"] is None and f["in_scope"] == 0 and f["out_of_scope_only_turns"] == 0
    # K and m not agreed: in scope when the orbit sits on a line under none of the readings (decision U5)
    f = P.scope_flags(True, True, (0.05, 0.30), None, None, 2000, None, [(1, (0, 0)), (3, (2, 1))])
    assert f["scope_off_line"] == 1 and f["in_scope"] == 1
    f = P.scope_flags(True, True, (0.25, 0.37), None, None, 2000, None, [(3, (1, 1)), (3, (2, 1))])   # on a line under one reading
    assert f["scope_off_line"] == 0 and f["in_scope"] == 0
    assert P.angle_distance((0.4, 0.75)) == pytest.approx(0.1) and P.turns((0.1, 0.9), 100) == pytest.approx(10.0)


def _item(prep, n=2000, mid=1000, seed_index=0, stored=None, long=None, label="stable", stored_is_verdict=False):
    p = {"orb": prep["orb"], "twist": prep["twist"], "label": {"verdict": label}, "refine": prep.get("refine")}
    return {"id": prep["id"], "set": "dev", "prep": p, "stored_label": stored, "stored_is_verdict": stored_is_verdict,
            "n_periods": n, "mid": mid, "long": long, "lin_seed_index": seed_index, "scope": None}


def test_predict_one_three_circuit_orbit_live(master, judge):
    r = master[master["set"] == "R3"].iloc[3]
    row = P.predict_orbit(_item(_prep(R3, r["orbit_id"]), seed_index=int(r["index_in_set"]),
                                long={"n_periods": 8000, "mid": 4000}))
    assert row["status"] == "ok" and row["prediction_kind"] == "radius"
    assert (row["K_A"], row["m1_A"], row["m2_A"]) == (3, 2, 1) == (row["K_B"], row["m1_B"], row["m2_B"])
    assert (row["K_C"], row["m1_C"] % 3, row["m2_C"] % 3) == (3, 2, 1)
    assert row["km_agree"] == 1 and row["K"] == 3 and row["P_abstains"] == 0
    j = judge.loc[("R3", r["orbit_id"])]
    for col in ("rho_S2", "aLb", "rho_self", "rho_cov", "rho_cov_c", "rho_geo", "rho_geo_K1", "rho_first_prim"):
        assert abs(row[col] / j[col] - 1) < 1e-9, col
    assert row["kappa_exact"] == pytest.approx(r["kappa_exact"], rel=1e-13) and row["L"] == r["L"] and row["mu"] == r["mu"]
    assert row["in_scope"] == 1 and row["turns_min"] == pytest.approx(r["turns_slow_angle"])
    assert row["turns_min_long"] == pytest.approx(4 * r["turns_slow_angle"])
    assert math.isfinite(row["L_long"]) and row["aLb_long"] == C.rho_aLb(row["L_long"])
    assert "cpu_predict" in row


def test_disagreement_of_the_two_calculations_is_an_abstention(master, monkeypatch):
    r = master[master["set"] == "R3"].iloc[3]
    real = P.primitive_fourier

    def other(orb, omega):
        out = real(orb, omega)
        out["m"] = (out["m"][0], (out["m"][1] + 1) % 3)
        return out
    monkeypatch.setattr(P, "primitive_fourier", other)
    row = P.predict_orbit(_item(_prep(R3, r["orbit_id"]), seed_index=int(r["index_in_set"])))
    assert row["status"] == "ok" and row["km_agree"] == 0 and row["K"] is None
    assert row["P_abstains"] == 1 and "disagree" in row["abstain_reason"]
    assert math.isnan(row["rho_geo"]) and math.isnan(row["rho_geo_dense"]) and math.isnan(row["rho_first_prim"])
    assert all(math.isnan(row[k]) for k in P.KM_COLUMNS)                     # the primary and every radius built on rho_geo
    assert math.isfinite(row["rho_S2"]) and math.isfinite(row["rho_cov_c"]) and math.isfinite(row["rho_geo_K1"])
    # decision U5: the orbit stays in scope (it sits on a line under none of the three readings); P abstains and is counted
    assert row["in_scope"] == 1 and row["scope_off_line"] == 1 and row["out_of_scope_only_turns"] == 0


def test_fourier_method_alone_on_a_single_circuit_orbit(master):
    r = master[master["set"] == "R4"].iloc[0]
    p = _prep(R4, r["orbit_id"])
    b = P.primitive_fourier(p["orb"], p["twist"]["omega"])
    assert b["K"] == 1 and b["m"] == (0, 0) and min(v for k, v in b["off_class"].items() if k > 1) > 1e-2
    a = P.primitive_state_return(p["orb"], p["twist"]["omega"])
    assert a["K"] == 1 and a["m"] == (0, 0) and min(v for k, v in a["mismatch"].items() if k > 1) > 1e-2


def _unstable_sampled_orbit():
    """A linearly unstable orbit that opening 1 sampled (development data since round 3 opened)."""
    sample = json.loads((RUN080 / "sample.json").read_text())["sample"]
    oid = next(s["id"] for s in sample if s["stratum"] == "un4")
    assert oid not in S.test_candidate_ids()
    return _prep(RUN080, oid)


def test_linearly_unstable_orbit_is_predicted_not_regular():
    p = _unstable_sampled_orbit()
    assert p["twist"]["status"].startswith("not_attempted")
    # the stored label is the verdict only under the rule label_source = stored_opened_family
    row = P.predict_orbit(_item(p, stored={"verdict": "unstable", "margin": -0.05}, label="sealed", stored_is_verdict=True))
    assert row["status"] == "ok" and row["verdict"] == "unstable" and row["linearly_stable"] == 0
    assert row["prediction_kind"] == "not_regular" and all(row[k] == 0.0 for k in P.RADIUS_COLUMNS)
    assert row["in_scope"] == 0 and row["mu"] > 1.0 and "stored rung-0 label" in row["verdict_source"]
    assert RUN.group_of(row, {"status": "ok"}) == "linearly_unstable"
    # review finding leakage-6: with any other label source a stored label never stands in for a computed verdict;
    # the orbit then has no verdict, every candidate abstains and the orbit counts as undecided
    row = P.predict_orbit(_item(p, stored={"verdict": "unstable", "margin": -0.05}, label="sealed"))
    assert row["status"] == "ok" and row["verdict"] is None and row["linearly_stable"] is None and row["verdict_stored"] == "unstable"
    assert row["prediction_kind"] == "abstain" and RUN.group_of(row, {"status": "ok"}) == "undecided"
    assert P.verdict_of({"label": {"verdict": "sealed"}}, {"verdict": "stable"}) == (None, "none")
    assert P.verdict_of({"label": {"verdict": "sealed"}}, {"verdict": "stable"}, True)[0] == "stable"
    assert P.verdict_of({"label": {"verdict": "sealed"}, "label_direct": {"verdict": "unstable"}}, {"verdict": "stable"}, True)[0] == "unstable"


def test_undecided_or_missing_twist_is_an_abstention(master):
    r = master[master["set"] == "R4"].iloc[0]
    p = _prep(R4, r["orbit_id"])
    row = P.predict_orbit(_item(p, label="undecided"))
    assert row["prediction_kind"] == "abstain" and row["in_scope"] == 0 and math.isnan(row["rho_geo"])
    q = dict(p, twist={"status": "ill_conditioned"})
    row = P.predict_orbit(_item(q))
    assert row["prediction_kind"] == "abstain" and "twist status" in row["abstain_reason"] and math.isnan(row["rho_S2"])
    assert RUN.group_of(row, {"status": "ok"}) == "out_of_scope_other"
    assert RUN.group_of(None, {"status": "error"}) == "prep_failed"


def test_predict_check_on_401_development_orbits():
    f = DEV / "predict_check.csv"
    if not f.exists():
        pytest.skip("run r3_dev_checks.py predict first")
    d = pd.read_csv(f)
    assert len(d) == 401 and (d["status"] == "ok").all()
    assert d["c_max_abs_diff_over_max_abs"].max() == 0.0 and d["w_max_abs_diff"].max() == 0.0      # copy of experiment 105
    assert d["rel_L"].max() == 0.0 and d["rel_mu"].max() == 0.0 and d["rel_kappa_exact"].max() < 1e-13  # copy of 104
    for col in ("rel_rho_S2", "rel_aLb", "rel_rho_self", "rel_rho_cov", "rel_rho_cov_c", "rel_rho_geo", "rel_rho_geo_K1",
                "rel_rho_first_prim", "rel_rho_geo_dense"):
        assert d[col].max() < 1e-9, col                      # predictions.csv of experiment 106 holds 12 digits
    assert (d["km_agree"] == 1).all()
    case1 = d[d["set"].isin(["R3", "pilot1"])]
    assert len(case1) == 79 and (case1["K"] == 3).all() and (case1["m_1"] == 2).all() and (case1["m_2"] == 1).all()
    rest = d[~d["set"].isin(["R3", "pilot1"])]
    assert len(rest) == 322 and (rest["K"] == 1).all() and (rest["m_1"] == 0).all() and (rest["m_2"] == 0).all()
    assert (d["K_A"] == d["K_stored_105"]).all() and (d["m1_A"] == d["m1_stored_105"]).all()
    assert (d["P_abstains"] == 0).all() and (d["P_infinite"] == 0).all()


# ---------------------------------------------------------------------------------------------
# sets
# ---------------------------------------------------------------------------------------------
def test_set_A_rerun_gives_the_registered_list(cfg_test):
    sc = cfg_test["sets"]["A"]
    entries, info = S.build_A(sc, write=False)
    assert info["unchanged"] is True and info["sha256_of_the_rerun"] == sc["candidates_sha256"]
    assert len(entries) == 223 and len({e["id"] for e in entries}) == 223
    assert info["entries_by_stored_verdict"] == {"stable": 143, "unstable": 80}
    assert info["entries_by_stratum"] == sc["orbits_per_stratum"]
    assert [e["lin_seed_index"] for e in entries] == list(range(223))
    assert info["n_excluded_rerun"] == 1172
    dev = set(pd.read_parquet(S.MASTER, columns=["orbit_id"])["orbit_id"])
    assert len({e["id"] for e in entries} & dev) == 0
    sampled = {s["id"] for s in json.loads((RUN080 / "sample.json").read_text())["sample"]}
    assert len({e["id"] for e in entries} & sampled) == 0


def test_set_A_rerun_notices_a_new_exclusion(cfg_test, monkeypatch):
    """A result file that names a proposed orbit must change the list. The scan of results/ is
    replaced by one that also reports a made-up file; nothing is written under results/.
    Second case: the rule of set A has little slack. With the first proposed orbit of st4 excluded
    the walk takes other orbits, and the stratum un3 (49 orbits pass the guard) may then not reach
    its 16: the rerun stops and says so, which is also a notice."""
    sc = cfg_test["sets"]["A"]
    real = S.scan_results
    old = json.loads((ROOT / sc["candidates_file"]).read_text())["strata"]
    victim = {"un5": old["un5"]["proposed_sample"][-1], "st4": old["st4"]["proposed_sample"][0]}
    which = {"name": "un5"}

    def scan(regex, n_family, **kw):
        rows, named, skipped = real(regex, n_family, **kw)
        rows.append({"file": "results/999_made_up/file.json", "ids": {victim[which["name"]]}})
        return rows, named | {victim[which["name"]]}, skipped
    monkeypatch.setattr(S, "scan_results", scan)
    cand, excl = S.rerun_A(sc)
    assert excl["n_excluded"] == 1173
    assert sum(victim["un5"] in s["proposed_sample"] for s in cand["strata"].values()) == 0
    assert all(cand["strata"][n]["proposed_sample"] == old[n]["proposed_sample"] for n in old if n != "un5")
    assert len(cand["strata"]["un5"]["proposed_sample"]) == 32
    assert hashlib.sha256(S.json_text(cand).encode()).hexdigest() != sc["candidates_sha256"]
    which["name"] = "st4"
    try:
        cand, excl = S.rerun_A(sc)
        changed = hashlib.sha256(S.json_text(cand).encode()).hexdigest() != sc["candidates_sha256"]
        assert changed and sum(victim["st4"] in s["proposed_sample"] for s in cand["strata"].values()) == 0
    except SystemExit as e:
        assert "pass the guard and the spacing" in str(e)


def test_set_D_list(cfg_test):
    sc = cfg_test["sets"]["D"]
    entries, info = S.read_candidate_file(sc)
    assert len(entries) == 256 and info["sha256"] == sc["candidates_sha256"]
    chk = S.check_candidates_not_named(sc, "liliao_large/roadmap_case1", [e["id"] for e in entries])
    assert chk["candidates_named_in_a_result_file"] == 0
    bad = dict(sc, candidates_sha256="0" * 64)
    with pytest.raises(SystemExit):
        S.read_candidate_file(bad)


def test_set_C2_draw_is_reproducible(cfg_test):
    sc = cfg_test["sets"]["C2"]
    f = ROOT / sc["candidates_file"]
    assert RL.sha256(f) == sc["candidates_sha256"]
    cand, excl = S.draw_C2(dict(sc["draw"], source=sc["source"], subset=sc["subset"], exclusion_scan=sc["exclusion_scan"]),
                           write=False)
    assert S.json_text(cand) == f.read_text()
    ids = cand["candidates_in_draw_order"]
    assert len(ids) == 1024 == len(set(ids)) and cand["seed"] == 20261229
    assert len(set(ids) & set(excl["named_ids"])) == 0
    dev = set(pd.read_parquet(S.MASTER, columns=["orbit_id"])["orbit_id"])
    assert len(set(ids) & dev) == 0
    ix = pd.read_parquet(ROOT / sc["draw"]["orbit_index"], columns=["record_id", "subset", "is_view", "orbit_id"])
    ix = ix[(ix.subset == "roadmap_case2") & (~ix.is_view)].set_index("record_id")
    assert ix.loc[ids, "orbit_id"].nunique() == 1024                       # one record per orbit
    named_orbits = set(ix.loc[[i for i in excl["named_ids"] if i in ix.index], "orbit_id"])
    assert len(set(ix.loc[ids, "orbit_id"]) & named_orbits) == 0
    entries, info = S.read_candidate_file(sc)
    assert [e["id"] for e in entries] == ids and [e["lin_seed_index"] for e in entries] == list(range(1024))


def test_set_L_generator_interface(cfg_test):
    from rfi_r3 import catalog_round3 as cat3
    g = cfg_test["sets"]["L"]["generator"]
    if not (ROOT / g["module"]).exists():
        pytest.skip("the generator of experiment 111 does not exist yet")
    recs = cat3.load_generated(g["module"], g["function"])
    assert len(recs) > 0 and len({r["id"] for r in recs}) == len(recs)
    for r in recs[:20]:
        assert r["dim"] == 2 and len(r["masses"]) == 3 and np.shape(r["q0"]) == (3, 2) and np.shape(r["v0"]) == (3, 2)
        assert r["period"] > 0 and cat3.stability_keys_left(r) == []
    import run_regular_test as rrt
    assert set(rrt.slim_rec(recs[0])) == set(rrt.REC_KEYS)


def test_generated_walk_is_one_more_entry_of_a_config(cfg_test, tmp_path):
    mod = tmp_path / "fake_family.py"
    mod.write_text("def test_list():\n    return [{'id': 'fake:%d' % i, 'dim': 2, 'masses': [1.0, 1.0, 1.0], "
                   "'q0': [[0, 0], [1, 0], [0, 1]], 'v0': [[0, 0], [0, 1], [1, 0]], 'period': 1.0, "
                   "'given': {'a': 1.0 + i, 'b': 2.0, 'c': 3.0}} for i in range(5)]\n")
    sc = {"kind": "generated_walk", "generator": {"module": str(mod), "function": "test_list"},
          "parameters": {"names": ["a", "b", "c"], "given_keys": ["a", "b", "c"]}}
    entries, recs, info = S.generated_entries(sc)       # an absolute module path is taken as it is
    assert [e["id"] for e in entries] == ["fake:%d" % i for i in range(5)] and info["n_candidates"] == 5
    assert [e["lin_seed_index"] for e in entries] == list(range(5)) and set(recs) == {e["id"] for e in entries}
    assert [e["par_a"] for e in entries] == [1.0, 2.0, 3.0, 4.0, 5.0]
    if not RL.MANIFEST.exists():
        cfg = copy.deepcopy(cfg_test)
        cfg["sets"]["X"] = sc
        with pytest.raises(SystemExit):                 # a config of phase 'test' builds no set before the freeze
            S.build_set(cfg, "X")


def test_rehearsal_orbits_are_development_orbits(cfg_reh, master):
    banned = S.test_candidate_ids()
    assert len(banned) > 3000
    assert len(set(master["orbit_id"]) & banned) == 0
    n = 0
    for name, sc in cfg_reh["sets"].items():
        if name not in CATALOGUE_REHEARSAL:
            continue
        entries, info = S.development_entries(sc)
        sub = master[master["set"] == sc["development_set"]].set_index("orbit_id")
        outside = [e for e in entries if e["id"] not in sub.index]
        for e in entries:
            if e["id"] in sub.index:
                assert e["lin_seed_index"] == int(sub.loc[e["id"], "index_in_set"])
        # review finding code-7: the one orbit outside the master table is a linearly unstable orbit that opening 1 sampled
        assert len(outside) == (1 if name == "dev_opened" else 0) == info["entries_from_the_sample_of_opening_1_outside_the_master_table"]
        if outside:
            sample = {s_["id"]: s_ for s_ in json.loads((RUN080 / "sample.json").read_text())["sample"]}
            assert sample[outside[0]["id"]]["stratum"] == "un4" and outside[0]["id"] not in banned
        n += len(entries)
    assert n == 13                                       # 3 + 2 listed, 8 candidates of the walk (2 are taken)
    no_flag = {k: v for k, v in cfg_reh["sets"]["dev_opened"].items() if k != "also_sampled_by_opening_1"}
    with pytest.raises(SystemExit):                      # without the key only rows of the master table are accepted
        S.development_entries(no_flag)
    with pytest.raises(SystemExit):                      # the key is for the opened family only
        S.development_entries(dict(cfg_reh["sets"]["dev_R4"], also_sampled_by_opening_1=True))
    bad = dict(cfg_reh["sets"]["dev_R4"], orbit_ids=["liliao_large:roadmap_case2:0.1000_0.1000"])
    with pytest.raises(SystemExit):
        S.development_entries(bad)


# ---------------------------------------------------------------------------------------------
# tables
# ---------------------------------------------------------------------------------------------
def test_rho50_coded_cases():
    r = [1e-3, 1e-2, 1e-1]
    assert T.rho50_coded(r, [1.0, 1.0, 1.0]) == (pytest.approx(0.3), 1)
    assert T.rho50_coded(r, [0.4, 1.0, 0.0]) == (pytest.approx(1e-3 / 3), -1)
    v, code = T.rho50_coded(r, [1.0, 0.75, 0.25])
    assert code == 0 and v == pytest.approx(math.sqrt(1e-2 * 1e-1))
    v, code = T.rho50_coded(r, [1.0, 0.5, 0.0])          # exactly 1/2 counts as "at least 1/2"
    assert code == 0 and v == pytest.approx(1e-2)
    v, code = T.rho50_coded([1e-3, 1e-2, 1e-1, 1.0], [1.0, 0.0, 1.0, 0.0])   # the FIRST downward crossing
    assert code == 0 and 1e-3 < v < 1e-2


def test_rho50_coded_equals_the_master_table_for_441_rows(master):
    M = _load(ROOT / "experiments" / "104_dev_master" / "m_lib.py", "m_lib_104_original")
    sh = pd.read_parquet(ROOT / "results/104_dev_master/dev_share_curves.parquet").sort_values(["set", "orbit_id", "rho"])
    n = 0
    for (s, o), g in sh.groupby(["set", "orbit_id"], sort=False):
        mine = T.rho50_coded(g["rho"].tolist(), g["share_v2_final"].tolist())
        assert mine == M.rho50_coded(g["rho"].tolist(), g["share_v2_final"].tolist())
        row = master[(master["set"] == s) & (master["orbit_id"] == o)].iloc[0]
        assert mine == (row["rho50_v2_final"], row["rho50_code_v2_final"])
        n += 1
    assert n == 441


def test_share_curve_of_one_R4_orbit_live(master):
    """Linear excursions computed by the pipeline's function for the stored neighbours of one
    development orbit at three rungs; the shares must equal the master table exactly."""
    r = master[master["set"] == "R4"].iloc[5]
    orb = _prep(R4, r["orbit_id"])["orb"]
    rungs = {4: 1e-3, 5: 3e-3, 6: 1e-2}
    recs = [x for x in RL.read_jsonl(R4 / "neighbours.jsonl") if x["orbit"] == r["orbit_id"] and x["rho_index"] in rungs]
    assert len(recs) == 48
    for x in recs:
        x["linear"] = W.linear_for(orb, x, 20261224, [1000, 2000], float(r["mu"]))
    curve = T.share_curve(recs, 2000, float(r["mu"]))
    assert [c["rho_index"] for c in curve] == [4, 5, 6] and all(c["n"] == 16 for c in curve)
    for c in curve:
        assert c["share_v2"] == r[f"share_v2_final_r{c['rho_index']:02d}"]
        assert c["share_off"] == r[f"share_off_final_r{c['rho_index']:02d}"]
    half = T.share_curve(recs, 1000, float(r["mu"]))
    assert [c["share_v2"] for c in half] == [r[f"share_v2_half_r{j:02d}"] for j in (4, 5, 6)]


def test_tables_check_on_R4_and_R3():
    f = DEV / "tables_check_summary.json"
    if not f.exists():
        pytest.skip("run r3_dev_checks.py tables first")
    s = json.loads(f.read_text())["sets"]
    for name in ("R4", "R3"):
        assert s[name]["orbits"] == 48 and s[name]["shares_that_differ"] == 0 and s[name]["shares_compared"] > 1000
        for k in ("rho50_v2_final_equal", "rho50_v2_half_equal", "rho50_off_final_equal", "rho50_v2_final_own_ladder_equal"):
            assert s[name][k] == "48 of 48", (name, k)


# ---------------------------------------------------------------------------------------------
# neighbour worker
# ---------------------------------------------------------------------------------------------
def test_neighbour_worker_reproduces_a_stored_record(cfg_test, master):
    from rfi import neighbourhood as nb
    r = master[master["set"] == "R4"].iloc[0]
    orb = _prep(R4, r["orbit_id"])["orb"]
    fr = RL.frozen_config(cfg_test)
    jobs = nb.make_jobs(orb, cfg_test["sets"]["A"]["rho_ladder"], 1, RL.run_cfg_for(fr, 2000, 1000), tag="iso")
    job = dict(jobs[6], mu=float(r["mu"]))                                 # rho = 0.01, k = 0
    res = W.neighbour_work(job)
    old = next(x for x in RL.read_jsonl(R4 / "neighbours.jsonl") if x["id"] == job["id"])
    drop = ("cpu_integrate", "cpu_indicators", "cpu_linear", "cpu_total", "wall_seconds", "linear")
    assert {k: v for k, v in res.items() if k not in drop} == {k: v for k, v in old.items() if k not in drop}
    assert set(res) - set(old) <= {"linear", "cpu_linear", "wall_seconds", "cpu_total"}
    import label_v2 as V2
    for N in (1000, 2000):
        if V2.base_label(res, N) == "regular":
            assert res["linear"][str(N)]["span"] == N and res["linear"][str(N)]["excursion"] > 0
        else:
            assert str(N) not in res["linear"]


def test_neighbour_worker_on_a_linearly_unstable_orbit():
    """Short run (8 periods) around a linearly unstable development orbit: the linear excursion is
    taken over the span P* of label v2, which is shorter than the horizon when mu^N > 3."""
    import label_v2 as V2
    from rfi import neighbourhood as nb
    p = _unstable_sampled_orbit()
    mu = V2.orbit_context(p["orb"])["mu"]
    cfg = dict(nb.DEFAULT_CONFIG, n_periods=8, horizons=[4, 8])
    job = dict(nb.make_jobs(p["orb"], [1e-5], 1, cfg, tag="iso")[0], mu=mu)
    res = W.neighbour_work(job)
    assert res["status"] in ("completed", "escape", "close", "steplimit") and "linear_error" not in res
    for N in (4, 8):
        if V2.base_label(res, N) == "regular":
            assert res["linear"][str(N)]["span"] == V2.span_periods(mu, N)
            assert V2.label(res, N, {"mu": mu}) in ("regular_near", "regular_not_near")


# ---------------------------------------------------------------------------------------------
# the rehearsal run
# ---------------------------------------------------------------------------------------------
def _reh(name):
    d = REH / name
    if not (d / "orbit_table.csv").exists():
        pytest.skip("run the rehearsal first (README section 5)")
    return d


@pytest.mark.parametrize("name", ["dev_opened", "dev_R4", "dev_R3", "dev_L", "dev_H", "dev_U"])
def test_rehearsal_order_of_operations(name):
    d = _reh(name)
    RUN.check_predictions_fixed(d)
    stages = [s["stage"] for s in RL.read_jsonl(d / "stages.jsonl")]
    assert stages.index("predict") < stages.index("neighbours") < stages.index("tables")
    line = next(s for s in RL.read_jsonl(d / "stages.jsonl") if s["stage"] == "neighbours")
    assert line["info"]["predictions_sha256_checked_before_the_runs"] == RL.sha256(d / "predictions.csv")
    used = json.loads((d / "config_used.json").read_text())
    assert used["phase"] == "development_rehearsal" and used["unseal_variable_set"] is False
    assert os.path.getmtime(d / "predictions.sha256") <= os.path.getmtime(d / "neighbours.jsonl")


def test_rehearsal_predictions_equal_experiment_106(judge, cfg_reh):
    n = 0
    for name, sc in cfg_reh["sets"].items():
        if name not in CATALOGUE_REHEARSAL:
            continue
        pred = pd.read_csv(_reh(name) / "predictions.csv")
        for _, p in pred.iterrows():
            if p["linearly_stable"] != 1:                # the negative control of dev_opened has no radius to compare
                continue
            j = judge.loc[(sc["development_set"], p["orbit_id"])]
            for col in ("rho_S2", "aLb", "rho_self", "rho_cov", "rho_cov_c", "rho_geo", "rho_geo_K1", "rho_first_prim"):
                assert abs(p[col] / j[col] - 1) < 1e-9, (name, col)
            assert int(p["K"]) == int(j["K"]) and int(p["m_1"]) == int(j["m_1"]) and int(p["m_2"]) == int(j["m_2"])
            n += 1
    assert n == 6


def test_rehearsal_walk_and_second_measurement():
    d = _reh("dev_R3")
    sel = json.loads((d / "selection.json").read_text())
    assert sel["complete"] and sel["selected_by_group"] == {"short_horizon": 1, "in_scope": 1}
    assert [p["pool"] for p in sel["pools"]] == [2, 4] and sel["n_walked"] == 4
    assert sel["counted_not_measured"]["linearly_stable_out_of_scope"] == 2
    taken = [e for e in sel["entries"] if e["selected"]]
    assert [e["group"] for e in taken] == ["short_horizon", "in_scope"]
    assert taken[0]["second_measurement"] == {"n_periods": 8000, "mid": 4000} and taken[1]["second_measurement"] is None
    long = RL.read_jsonl(d / "neighbours_long.jsonl")
    assert len(long) == 36 and {r["orbit"] for r in long} == {taken[0]["id"]}
    assert all(set(r["horizons"]) == {"4000", "8000"} for r in long if r["status"] == "completed")
    main = {(r["rho_index"], r["k"]): r for r in RL.read_jsonl(d / "neighbours.jsonl") if r["orbit"] == taken[0]["id"]}
    assert all(r["phase"] == main[(r["rho_index"], r["k"])]["phase"] and r["norm"] == main[(r["rho_index"], r["k"])]["norm"]
               for r in long)                                       # the same neighbours
    t = pd.read_csv(d / "orbit_table.csv").set_index("orbit_id")
    assert t.loc[taken[0]["id"], "rho50_code_v2_long"] in (-1, 0, 1) and np.isnan(t.loc[taken[1]["id"], "rho50_v2_long"])
    assert t.loc[taken[0]["id"], "n_periods_long"] == 8000 and np.isfinite(t.loc[taken[0]["id"], "aLb_long"])


def test_rehearsal_tables_and_neighbours_against_stored_runs():
    f = REH / "rehearsal_check.json"
    if not f.exists():
        pytest.skip("run r3_dev_checks.py rehearsal first")
    s = json.loads(f.read_text())
    assert s["predictions_equal_experiment_106_to_1e-9"] is True
    for name in ("dev_opened", "dev_R4", "dev_R3"):
        x = s["sets"][name]
        k = 3 if name == "dev_opened" else 2             # dev_opened: two linearly stable orbits and one negative control
        assert x["orbits"] == k and x["orbit_table_complete"] == k and x["neighbour_records"] == 36 * k
        assert x["neighbour_records_with_a_stored_twin"] == 36 * k == x["of_them_equal_field_for_field_except_timing_id_and_linear"]
        assert x["reference_state_and_twist_equal_the_stored_prep_rows"] == f"{k} of {k}"
    assert s["sets"]["dev_opened"]["groups"] == {"in_scope": 2, "linearly_unstable": 1}
    for name in ("dev_opened", "dev_R4", "dev_R3"):
        t = pd.read_csv(REH / name / "orbit_table.csv")
        assert {"orbit_id", "set", "in_scope", "P", "PE", "PN", "PEN", "C3", "E_perp", "cap_E", "rho_geo", "rho_S2",
                "rho_cov_c", "rho_cov_c_PE", "rho_self", "aLb", "rho_geo_dense", "P_dense",
                "rho_geo_K1", "rho_first_prim", "rho50_v2_final", "rho50_code_v2_final", "share_v2_final_r00",
                "share_v2_final_r08", "n_r00"} <= set(t.columns)
        c = pd.read_csv(REH / name / "share_curves.csv")
        assert {"orbit_id", "which", "horizon", "rho", "n", "n_regular_v2", "share_v2"} <= set(c.columns)
        assert (c[c["which"] == "final"].groupby("orbit_id")["rho"].count() == 9).all() and (c["n"] == 4).all()
