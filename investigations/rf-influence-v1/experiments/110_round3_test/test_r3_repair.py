"""Experiment 110: tests of the repairs made after the three adversarial reviews of 26 December 2026.

STATUS ON 26 DECEMBER 2026: DEVELOPMENT PHASE. Nothing here is frozen and nothing here is a test
result. No orbit of a test set is labelled, prepared, predicted or measured by this file, and
nothing of the family hpro114 is read. Where a test needs a run folder it copies a folder of the
rehearsal on DEVELOPMENT orbits (results/110_round3_test/rehearsal_dev_v4/) into a temporary
folder; such a test is skipped when the rehearsal has not been run.

Run from the campaign folder (about 20 s, one process):
    .env/bin/python -B -m pytest experiments/110_round3_test/test_r3_repair.py -q -p no:cacheprovider

Each test names the review finding it belongs to (notes/15_round3_review_response.md):
    leakage-1, code-4    fixed predictions are never replaced; the seal; the tables and the analysis
                         verify the checksums again
    leakage-2            the five raw catalogue files are on the freeze list and equal the
                         checksums of the loader's manifest
    leakage-3            comparator NN (the nearest measured development orbit)
    leakage-7            the two candidates of C2 that are named under data/
    leakage-13           the guard runs only the three generator modules
    leakage-15           a test run refuses --stage all and needs the predictions of all sets
    leakage-16           the overall conclusion asks for one manifest checksum
    statistics-11        options of the analysis that a test run refuses
    code-2               the second measurement leaves out an orbit with incomplete main runs
    code-3               a lost job stops stage 1
    code-6               the twist is computed for the state that the verdict belongs to
    code-11              error lines are dropped through a file written beside and renamed

Added after the last check before the freeze (notes/17_prefreeze_response.md; the findings are
those of notes/16_prefreeze_testpath.md, notes/16_prefreeze_repairs.md, notes/16_prefreeze_coldread.md):
    testpath-TP-1        a job that ends its worker process loses only itself
    testpath-TP-2        a start in which no job finished does not block the next start
    testpath-TP-3, repairs-R7   the analysis script asks for the manifest when it is called directly
    testpath-TP-4, repairs-R5   the stage analyse does not end with exit code 0 when the analysis refused
    testpath-TP-5, -TP-6, -TP-8, coldread-F1, -F3   starts that ended with jobs in error are counted;
                         the order of the stages of a test run; the number of worker processes in the logs
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import pathlib
import re
import shutil
import sys

import numpy as np
import pandas as pd
import pytest

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import r3_lib as RL  # noqa: E402
import r3_run as RUN  # noqa: E402
import r3_sets as S  # noqa: E402
import r3_tables as T  # noqa: E402
import r3_workers as W  # noqa: E402
import r3_analyse as AN  # noqa: E402

REH = RL.RESULTS / "rehearsal_dev_v4"
RAW = ("data/raw/liliao_large/non-hierarchical-3b-supplementary_data.txt",
       "data/raw/liliao_large/roadmap/Data/case1_periodic_orbit.dat",
       "data/raw/liliao_large/roadmap/Data/case2_periodic_orbit.dat",
       "data/raw/liliao_large/roadmap/Data/case1_classification.dat",
       "data/raw/liliao_large/roadmap/Data/case2_classification.dat")


@pytest.fixture(scope="module")
def cfg_test():
    return json.loads((HERE / "config_round3.json").read_text())


@pytest.fixture(scope="module")
def cfg_reh():
    return json.loads((HERE / "config_rehearsal.json").read_text())


def _copy_of_rehearsal(name, tmp_path):
    d = REH / name
    if not (d / "orbit_table.csv").exists():
        pytest.skip("run the rehearsal first (README section 5)")
    out = tmp_path / name
    shutil.copytree(d, out)
    return out


# ---------------------------------------------------------------------------------------------
# leakage-2: raw catalogue files
# ---------------------------------------------------------------------------------------------
def test_raw_catalogue_files_are_on_the_freeze_list_and_equal_the_loaders_manifest():
    man = {e["local_path"]: e["sha256"] for e in json.loads((ROOT / "data/liliao_large/MANIFEST.json").read_text())["files"]}
    for f in RAW:
        assert f in RL.ROUND3_FILES and f in RL.FREEZE_FILES
        assert RL.sha256(ROOT / f) == man[f], f
        assert "sealed" not in f.split("/")
    # the loader itself compares no checksum: that is why the manifest of round 3 pins the files
    src = (ROOT / "data/liliao_large/loader.py").read_text()
    assert "import hashlib" not in src and "hashlib." not in src


# ---------------------------------------------------------------------------------------------
# leakage-1, code-4: the seal and the fixed predictions
# ---------------------------------------------------------------------------------------------
def test_seal_does_not_depend_on_run_times(tmp_path):
    """The digest of the preparation rows leaves out the one run-time field of the stored orbit, so
    the seal is the same when stage 1 is run again from nothing."""
    import test_r3_pipeline as TP
    sha = TP._made_up_run_folder(tmp_path)
    rows = RL.read_jsonl(tmp_path / "prep.jsonl")
    (tmp_path / "prep.jsonl").write_text("".join(json.dumps(dict(r, orb=dict(r["orb"], cpu_per_period=0.001 * k))) + "\n" for k, r in enumerate(rows)))
    assert RL.prep_digest(tmp_path) == sha["prep_rows_of_selected_orbits"] and RL.ORB_TIMING_KEYS == ("cpu_per_period",)
    # no module of the pipeline or of the frozen code reads that field
    for f in list((ROOT / "src" / "rfi").glob("*.py")) + list(HERE.glob("r3_*.py")) + [ROOT / "experiments/080_lockbox/run_regular_test.py"]:
        src = f.read_text()
        if f.name == "neighbourhood.py":
            assert src.count("cpu_per_period") == 1          # where it is written
        elif f.name != "r3_lib.py":
            assert "cpu_per_period" not in src, f.name
    # two rehearsals from empty folders give the same seal: the one on record (made after the last
    # check before the freeze) and the one before it (rehearsal_dev_v3, made after the repair)
    for name in ("dev_R4", "dev_H"):
        a, b = REH / name, RL.RESULTS / "rehearsal_dev_v3" / name
        if (a / "predictions.sha256").exists() and (b / "prep.jsonl").exists():
            assert RL.check_predictions_fixed(a)["prep_rows_of_selected_orbits"] == RL.prep_digest(b)
            assert RL.sha256(a / "predictions.csv") == RL.sha256(b / "predictions.csv") and RL.sha256(a / "selection.json") == RL.sha256(b / "selection.json")


def test_seal_is_the_checksum_of_the_three_recorded_lines():
    shas = {"predictions.csv": "a" * 64, "selection.json": "b" * 64, "prep_rows_of_selected_orbits": "c" * 64}
    text = f"{'a' * 64}  predictions.csv\n{'b' * 64}  selection.json\n{'c' * 64}  prep_rows_of_selected_orbits\n"
    assert RL.seal_of(shas) == hashlib.sha256(text.encode()).hexdigest()
    assert RL.SEALED_NAMES == ("predictions.csv", "selection.json", "prep_rows_of_selected_orbits")


def test_stage_1_never_replaces_fixed_predictions(tmp_path, cfg_reh):
    """The reviewers' check: one number of a stored prediction row is changed by hand and stage 1 is
    started again. Before the repair it rewrote predictions.csv and its checksum without a word."""
    out = _copy_of_rehearsal("dev_R4", tmp_path)
    before = {f: (out / f).read_bytes() for f in ("predictions.csv", "selection.json", "predictions.sha256")}
    seal = RL.check_predictions_fixed(out)["seal"]
    ctx = {"cfg": cfg_reh, "sc": cfg_reh["sets"]["dev_R4"], "out": out, "name": "dev_R4", "workers": 1, "frozen": RL.frozen_config(cfg_reh)}
    # unchanged inputs: stage 1 recomputes the selection from the stored rows, finds the recorded checksums and rewrites nothing
    s = RUN.stage_predict(ctx)
    assert s["seal"] == seal and {f: (out / f).read_bytes() for f in before} == before
    # one predicted radius doubled in predict.jsonl
    rows = RL.read_jsonl(out / "predict.jsonl")
    rows[0]["P"] = 2.0 * rows[0]["P"]
    (out / "predict.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    with pytest.raises(SystemExit) as e:
        RUN.stage_predict(ctx)
    assert "REFUSED" in str(e.value) and "predictions.csv" in str(e.value) and "never replaced" in str(e.value)
    assert {f: (out / f).read_bytes() for f in before} == before                 # nothing was written
    # the same refusal while no neighbour run exists yet (the gap of hours between stage 1 and stage 2 of set U)
    (out / "neighbours.jsonl").unlink()
    with pytest.raises(SystemExit):
        RUN.stage_predict(ctx)
    assert {f: (out / f).read_bytes() for f in before} == before


def test_neighbours_without_a_checksum_file_are_refused(tmp_path, cfg_reh):
    out = _copy_of_rehearsal("dev_R4", tmp_path)
    (out / "predictions.sha256").unlink()
    ctx = {"cfg": cfg_reh, "sc": cfg_reh["sets"]["dev_R4"], "out": out, "name": "dev_R4", "workers": 1, "frozen": RL.frozen_config(cfg_reh)}
    with pytest.raises(SystemExit) as e:
        RUN.stage_predict(ctx)
    assert "neighbours.jsonl exists and predictions.sha256 does not" in str(e.value)
    with pytest.raises(SystemExit):
        RUN.stage_tables(dict(ctx, seal=None))


def test_tables_and_analysis_verify_the_fixed_predictions(tmp_path, cfg_reh):
    out = _copy_of_rehearsal("dev_R4", tmp_path)
    meta = json.loads((out / "tables_meta.json").read_text())
    fixed = RL.check_predictions_fixed(out)
    assert meta["fixed_predictions"]["seal"] == fixed["seal"] and meta["fixed_predictions"]["predictions_sha256"] == RL.sha256(out / "predictions.csv")
    rep = json.loads((out / "analysis" / "r3_analysis_dev_R4.json").read_text()) if (out / "analysis" / "r3_analysis_dev_R4.json").exists() \
        else json.loads(next((out / "analysis").glob("r3_analysis_*.json")).read_text())
    assert rep["inputs"]["seal"] == fixed["seal"] and rep["inputs"]["orbit_table_against_predictions"]["equal"] is True
    assert {"group", "in_scope", "P"} <= set(rep["inputs"]["orbit_table_against_predictions"]["columns_compared"])
    # the orbit table against predictions.csv: a changed radius in the table is noticed
    t = pd.read_csv(out / "orbit_table.csv")
    assert AN._compare_with_predictions(out, t)["equal"] is True
    t2 = t.copy()
    t2.loc[0, "P"] = 2.0 * t2.loc[0, "P"]
    with pytest.raises(SystemExit) as e:
        AN._compare_with_predictions(out, t2)
    assert "differ from predictions.csv" in str(e.value)
    t3 = t.copy()
    t3.loc[0, "in_scope"] = 1 - int(t3.loc[0, "in_scope"])
    with pytest.raises(SystemExit):
        AN._compare_with_predictions(out, t3)
    # a changed predictions.csv stops the tables stage
    (out / "predictions.csv").write_text((out / "predictions.csv").read_text().replace("dev_R4", "dev_R4 "))
    with pytest.raises(SystemExit):
        T.write_tables(out)


# ---------------------------------------------------------------------------------------------
# leakage-15, code-4: rules of a test run
# ---------------------------------------------------------------------------------------------
def test_rules_of_a_test_run(cfg_test, cfg_reh):
    with pytest.raises(SystemExit) as e:
        RUN.rules_of_a_test_run(cfg_test, "all", None, "A")
    assert "REFUSED" in str(e.value) and "--stage all" in str(e.value)
    for stage in ("neighbours", "second", "recheck", "tables", "analyse"):
        with pytest.raises(SystemExit) as e:
            RUN.rules_of_a_test_run(cfg_test, stage, None, "U")
        assert "--seal" in str(e.value)
        RUN.rules_of_a_test_run(cfg_test, stage, "a" * 64, "U")
    # leakage-16: stage 1 of a test run is tied to the manifest checksum that the logbook holds
    with pytest.raises(SystemExit) as e:
        RUN.rules_of_a_test_run(cfg_test, "predict", None, "A")
    assert "--manifest-sha256" in str(e.value)
    with pytest.raises(SystemExit) as e:
        RUN.rules_of_a_test_run(cfg_test, "predict", None, "A", "a" * 64, "b" * 64)
    assert "does not have the SHA-256 given" in str(e.value)
    RUN.rules_of_a_test_run(cfg_test, "predict", None, "A", "A" * 64, "a" * 64)
    with pytest.raises(SystemExit):                                     # also a later stage, when the value is given and wrong
        RUN.rules_of_a_test_run(cfg_test, "tables", "c" * 64, "A", "a" * 64, "b" * 64)
    for stage in RUN.STAGES:                                             # a development rehearsal is not restricted
        RUN.rules_of_a_test_run(cfg_reh, stage, None, "dev_R4")
    with pytest.raises(SystemExit):
        RUN.require_seal({"cfg": cfg_test, "name": "A"}, "neighbours")
    assert RUN.require_seal({"cfg": cfg_test, "name": "A", "seal": "ab"}, "neighbours") == "ab"
    assert RUN.require_seal({"cfg": cfg_reh, "name": "dev_R4"}, "neighbours") is None


def test_no_neighbour_run_before_the_predictions_of_all_sets(tmp_path):
    import test_r3_pipeline as TP
    cfg = {"order_of_sets": ["A", "D", "C2"], "sets": {"A": {}, "D": {}, "C2": {}}, "out_root": "unused"}
    for name in ("A", "D"):
        (tmp_path / name).mkdir()
        TP._made_up_run_folder(tmp_path / name)
    with pytest.raises(SystemExit) as e:
        RL.check_all_sets_predicted(cfg, tmp_path)
    assert "['C2']" in str(e.value) and "REFUSED" in str(e.value)
    (tmp_path / "C2").mkdir()
    TP._made_up_run_folder(tmp_path / "C2")
    seals = RL.check_all_sets_predicted(cfg, tmp_path)
    assert sorted(seals) == ["A", "C2", "D"] and all(len(v) == 64 for v in seals.values())
    (tmp_path / "D" / "selection.json").write_text("{}\n")             # one set's files no longer carry their checksums
    with pytest.raises(SystemExit):
        RL.check_all_sets_predicted(cfg, tmp_path)


def test_analysis_options_that_a_test_run_refuses(cfg_test):
    cfg_file = str(HERE / "config_round3.json")
    for extra in (["--design", "D"], ["--boot", "500"], ["--out", "/tmp/x"], ["--horizon", "4000"], ["--development"],
                  ["--orbits", "a.csv", "--shares", "b.csv"]):
        with pytest.raises(SystemExit) as e:
            AN.main(["--config", cfg_file, "--set", "A"] + extra)
        assert "REFUSED" in str(e.value) and "not allowed with a config of phase 'test'" in str(e.value), extra
    with pytest.raises(SystemExit) as e:                               # also the overall conclusion
        AN.main(["--config", cfg_file, "--conclude", "--out", "/tmp/x"])
    assert "REFUSED" in str(e.value)
    assert not (ROOT / cfg_test["out_root"]).exists() or RL.MANIFEST.exists()


def test_conclusion_of_a_test_run_needs_one_manifest_checksum(tmp_path, monkeypatch):
    """leakage-16: the six reports must carry one and the same checksum of the manifest. Since the
    last check before the freeze the script also asks whether the manifest holds (r3_lib.check_freeze)
    and whether the reports carry the checksum of the manifest that holds now; for this test on a
    made-up folder the answer is made up too."""
    monkeypatch.setattr(RL, "check_freeze", lambda cfg: {"phase": "test", "manifest": "made up", "manifest_sha256": "m" * 64, "n_files": 0})
    # out_root is joined to the campaign folder by the script: a relative path that leads to tmp_path
    cfg = {"phase": "test", "out_root": os.path.relpath(tmp_path, ROOT), "sets": {}}
    cfg_file = tmp_path / "cfg.json"
    cfg_file.write_text(json.dumps(cfg))
    for k, name in enumerate(["A", "D", "C2", "L", "H", "U"]):
        d = tmp_path / name / "analysis"
        d.mkdir(parents=True)
        rep = {"verdict": {"set": "met", "sentence": "made up"}, "inputs": {"freeze": {"manifest_sha256": "m" * 64 if k else "x" * 64}, "seal": str(k) * 64}}
        if name == "A":
            rep["orbit_level"] = {"verdict": "met", "sentence": "made up"}
        (d / f"r3_analysis_{name}.json").write_text(json.dumps(rep))
    with pytest.raises(SystemExit) as e:
        AN.main(["--config", str(cfg_file), "--conclude"])
    assert "one and the same manifest checksum" in str(e.value)
    f = tmp_path / "A" / "analysis" / "r3_analysis_A.json"
    f.write_text(f.read_text().replace("x" * 64, "m" * 64))
    assert AN.main(["--config", str(cfg_file), "--conclude"]) == 0
    con = json.loads((tmp_path / "r3_conclusion.json").read_text())
    assert con["pattern"] == "all sets" and set(con["manifest_sha256_by_set"].values()) == {"m" * 64}
    assert con["seal_by_set"]["U"] == "5" * 64 and "m" * 64 in (tmp_path / "r3_conclusion.md").read_text()
    assert con["script_sha256"] == RL.sha256(HERE / "r3_analyse.py") and con["reports_found"] == sorted(["A", "D", "C2", "L", "H", "U"])
    # the reports carry one checksum, but not that of the manifest that holds now: refused
    monkeypatch.setattr(RL, "check_freeze", lambda cfg: {"phase": "test", "manifest": "made up", "manifest_sha256": "n" * 64, "n_files": 0})
    with pytest.raises(SystemExit) as e:
        AN.main(["--config", str(cfg_file), "--conclude"])
    assert "another manifest" in str(e.value)


# ---------------------------------------------------------------------------------------------
# code-3: lost jobs
# ---------------------------------------------------------------------------------------------
def test_a_lost_job_stops_stage_1():
    RUN._stop_on_lost_jobs({"skipped": 0, "ran": 3, "failed_ids": []}, "label", "dev")
    RUN._stop_on_lost_jobs(None, "label", "dev")
    with pytest.raises(SystemExit) as e:
        RUN._stop_on_lost_jobs({"skipped": 0, "ran": 3, "failed_ids": ["made-up-2"]}, "prediction", "dev")
    assert "STOPPED" in str(e.value) and "made-up-2" not in str(e.value) and "No selection and no predictions were written" in str(e.value)
    src = (HERE / "r3_run.py").read_text()
    body = src[src.index("def stage_predict(ctx):"):src.index("def check_predictions_fixed")]
    assert body.count("jobs.run(") == 3 == body.count("_stop_on_lost_jobs(info_")


# ---------------------------------------------------------------------------------------------
# code-2: second measurement
# ---------------------------------------------------------------------------------------------
def test_second_measurement_leaves_out_an_orbit_with_incomplete_main_runs(tmp_path, cfg_reh):
    out = _copy_of_rehearsal("dev_U", tmp_path)
    sc = cfg_reh["sets"]["dev_U"]
    ctx = {"cfg": cfg_reh, "sc": sc, "out": out, "name": "dev_U", "workers": 1}
    sel, prep, mu = RUN._selected(out)
    plan0 = json.loads((out / "second_plan.json").read_text())
    assert len(plan0["orbits"]) == 2 and "left_out_main_runs_incomplete" not in plan0
    assert RUN.second_plan(ctx, sel, mu) == plan0                      # the stored plan is the plan computed now
    # one main record of the earlier of the two orbits is removed
    first = [e["id"] for e in sel if e.get("second_measurement")][0]
    rows = RL.read_jsonl(out / "neighbours.jsonl")
    drop = next(i for i, r in enumerate(rows) if r["orbit"] == first)
    (out / "neighbours.jsonl").write_text("".join(json.dumps(r) + "\n" for i, r in enumerate(rows) if i != drop))
    with pytest.raises(SystemExit):                                    # a plan on file is never replaced by another
        RUN.second_plan(ctx, sel, mu)
    (out / "second_plan.json").unlink()
    plan = RUN.second_plan(ctx, sel, mu)
    assert list(plan["orbits"]) == [e["id"] for e in sel if e.get("second_measurement")][1:]
    left = plan["left_out_main_runs_incomplete"]
    assert len(left) == 1 and left[0]["id"] == first and left[0]["main_records_found"] == left[0]["main_records_planned"] - 1
    # the table marks the orbit as not complete, writes no share for it, and the analysis counts a technical failure
    t = T.orbit_table(out).set_index("orbit_id")
    assert t.loc[first, "complete"] == 0 and np.isnan(t.loc[first, "rho50_v2_final"])
    assert not [c for c in t.columns if c.startswith("share_v2_final_r") and np.isfinite(t.loc[first, c])]
    o, s_, _ = AN.from_pipeline(t.reset_index(), T.orbit_table(out, return_curves=True)[1])
    res = AN.analyse(o, s_, "U", design=dict(AN.REGISTERED["U"], min_in_scope=1, second_measurement=None), n_boot=20, n_perm=5, planned_neighbours=32)
    assert first in res["counts"]["technical_failure_ids"]


# ---------------------------------------------------------------------------------------------
# code-6: twist for the state that the verdict belongs to
# ---------------------------------------------------------------------------------------------
def test_second_twist_pass_rule():
    off = {"twist": {"status": "not_attempted_linearly_unstable"}}
    assert W.needs_second_twist_pass(off, {"verdict": "stable"}) is True
    assert W.needs_second_twist_pass(off, {"verdict": "undecided"}) is True
    assert W.needs_second_twist_pass(off, {"verdict": "unstable"}) is False
    assert W.needs_second_twist_pass({"twist": {"status": "ok"}}, {"verdict": "stable"}) is False
    assert W.needs_second_twist_pass({"twist": {"status": "not_attempted_not_planar"}}, {"verdict": "stable"}) is False


def test_prep_worker_computes_the_twist_when_only_the_label_of_the_state_used_says_linearly_stable(cfg_reh):
    """A linearly stable DEVELOPMENT orbit of the opened family, handed to the worker with S_bin = 0
    (as after a lost label job, or a catalogue state on the other side of the change of linear
    stability): the frozen worker alone leaves the twist out; the pipeline's worker computes it."""
    import run_regular_test as rrt
    from rfi_r3 import catalog_round3 as cat3
    oid = cfg_reh["sets"]["dev_opened"]["orbit_ids"][0]
    assert oid not in S.test_candidate_ids() and RL.refuse_unfrozen([oid]) == 0
    rec = next(r for r in cat3.load("liliao_large", "nonhier135445") if r["id"] == oid)
    frozen = RL.frozen_config(cfg_reh)
    item = {"id": oid, "rec": rrt.slim_rec(rec), "cfg": frozen, "S_bin": 0, "direct_label": True}
    alone = rrt.prep_work(item)
    assert alone["label"]["verdict"] == "sealed" and alone["twist"]["status"] == "not_attempted_linearly_unstable"
    out = W.prep_work(item)
    assert out["label_direct"]["verdict"] == "stable" and out["twist"]["status"] == "ok"
    assert out["twist_attempted_after_label_direct"] is True and out["S_bin_before_label_direct"] == 0
    # with S_bin = 1 from the start (the rehearsal on record) there is no second pass, and twist and reference state are the same
    f = REH / "dev_opened" / "prep.jsonl"
    if f.exists():
        ref = next(r for r in RL.read_jsonl(f) if r["id"] == oid)
        strip = lambda o: {k: v for k, v in o.items() if k not in RL.ORB_TIMING_KEYS}      # noqa: E731
        assert "twist_attempted_after_label_direct" not in ref and ref["twist"]["tau"] == out["twist"]["tau"]
        assert strip(ref["orb"]) == strip(out["orb"])


# ---------------------------------------------------------------------------------------------
# leakage-3: comparator NN
# ---------------------------------------------------------------------------------------------
def test_reference_table_of_NN_names_no_id_and_has_its_checksum(cfg_test, cfg_reh):
    nn = cfg_test["candidates"]["reported_no_bar"]["NN"]
    f = ROOT / nn["file"]
    assert nn["file"] in RL.ROUND3_FILES and RL.sha256(f) == nn["sha256"] == cfg_reh["candidates"]["reported_no_bar"]["NN"]["sha256"]
    text = f.read_text()
    assert not re.search(r"liliao_large[:/][a-z0-9_]+:[0-9]", text)            # no orbit id in plain text
    ref = json.loads(text)
    assert ref["far_above_grid_steps"] == 10 and set(ref["sets"]) == {"A", "D", "C2"}
    assert [ref["sets"][k]["grid_step"] for k in ("A", "D", "C2")] == [[0.001, 0.001], [0.01, 0.01], [0.1, 0.1]]
    assert [len(ref["sets"][k]["orbits"]) for k in ("A", "D", "C2")] == [137, 48, 77]
    assert [cfg_test["sets"][k].get("NN_key") for k in ("A", "D", "C2", "L", "H", "U")] == ["A", "D", "C2", None, None, None]
    # the leave-one-out numbers that the protocol quotes (section 10.10)
    loo = {k: ref["sets"][k]["leave_one_out_on_the_development_orbits"] for k in ref["sets"]}
    assert loo["D"]["half_width_of_x_NN"] == pytest.approx(0.081, abs=5e-4) and loo["D"]["half_width_of_x_P"] == pytest.approx(0.122, abs=5e-4)
    assert loo["C2"]["half_width_of_x_NN"] == pytest.approx(0.168, abs=5e-4) and loo["C2"]["half_width_of_x_P"] == pytest.approx(0.139, abs=5e-4)
    assert loo["A"]["half_width_of_x_NN"] == pytest.approx(0.537, abs=5e-4) and loo["A"]["half_width_of_x_P"] == pytest.approx(0.187, abs=5e-4)
    # no candidate of a test set shares its fingerprint with a development orbit of the table
    prints = {o[3] for k in ref["sets"] for o in ref["sets"][k]["orbits"]}
    assert not ({S.id_key(i) for i in S.test_candidate_ids()} & prints)


def test_nearest_development_orbit_by_hand(cfg_reh):
    ref = S.nn_reference(cfg_reh)
    fam = ref["sets"]["C2"]
    sc = {"NN_key": "C2"}
    a, b, r50, fid = fam["orbits"][0]
    # a made-up id two grid steps from that orbit in the mass of body 1: either that orbit is the nearest, or another is nearer
    oid = "liliao_large:roadmap_case2:%.4f_%.4f" % (a + 0.2, b)
    got = S.nearest_development_orbit(cfg_reh, sc, oid)
    d = np.array([max(abs(o[0] - (a + 0.2)) / 0.1, abs(o[1] - b) / 0.1) for o in fam["orbits"]])
    assert got["NN_grid_steps"] == pytest.approx(d.min(), abs=1e-6) and got["NN_grid_steps"] <= 2.0 + 1e-6
    assert got["NN"] in [o[2] for o, dd in zip(fam["orbits"], d) if abs(dd - d.min()) < 1e-6] and got["NN_band"] == S.NN_NEAR
    far = S.nearest_development_orbit(cfg_reh, sc, "liliao_large:roadmap_case2:900.0000_900.0000")
    assert far["NN_band"] == S.NN_FAR and far["NN_grid_steps"] > 10
    assert S.nearest_development_orbit(cfg_reh, {}, oid) == {}                 # a set without the key gets no column
    assert S.masses_of_id("liliao_large:nonhier135445:1.038_1.109") == (1.038, 1.109)
    assert (AN.NN_NEAR, AN.NN_FAR) == (S.NN_NEAR, S.NN_FAR) and AN.band_key(S.NN_FAR) == S.NN_FAR


def test_NN_leaves_the_orbit_itself_out_in_the_rehearsal(cfg_reh):
    for name in ("dev_opened", "dev_R3", "dev_R4"):
        d = REH / name
        if not (d / "predictions.csv").exists():
            pytest.skip("run the rehearsal first (README section 5)")
        pred = pd.read_csv(d / "predictions.csv")
        assert {"NN", "NN_grid_steps", "NN_band"} <= set(pred.columns)
        assert (pred["NN_grid_steps"] >= 1).all()                              # never the orbit itself (distance 0)
        for _, p in pred.iterrows():
            got = S.nearest_development_orbit(cfg_reh, cfg_reh["sets"][name], p["orbit_id"])
            assert got["NN_grid_steps"] == p["NN_grid_steps"] and got["NN_band"] == p["NN_band"]
            if p["linearly_stable"] == 1:
                assert got["NN"] == pytest.approx(p["NN"], rel=1e-12) and p["NN"] > 0
            else:
                assert p["NN"] == 0.0                                           # a linearly unstable orbit: "not regular at any rung"


# ---------------------------------------------------------------------------------------------
# leakage-7: candidates of C2 named under data/
# ---------------------------------------------------------------------------------------------
def test_the_two_candidates_of_C2_named_under_data_are_registered_by_position(cfg_test):
    named = cfg_test["sets"]["C2"]["candidates_named_in_files_under_data"]
    cand = json.loads((ROOT / cfg_test["sets"]["C2"]["candidates_file"]).read_text())["candidates_in_draw_order"]
    pos = {c: k for k, c in enumerate(cand)}
    rx = re.compile(rb"liliao_large:roadmap_case2:[0-9.]+_[0-9.]+")
    found = []
    for f in named["files"]:
        ids = {m.group(0).decode() for m in rx.finditer((ROOT / f).read_bytes())}
        found += [pos[i] for i in ids if i in pos]
    assert sorted(found) == named["draw_positions"] == [435, 765]
    assert min(named["draw_positions"]) > 240                           # beyond the pool that the walk is expected to need
    # the exclusion search of the pipeline reads results/ only, and file bytes only (stated in the protocol, section 6.4)
    src = (HERE / "r3_sets.py").read_text()
    assert '(ROOT / "results").iterdir()' in src


# ---------------------------------------------------------------------------------------------
# leakage-13: generator modules
# ---------------------------------------------------------------------------------------------
def test_guard_executes_only_the_three_generator_modules(tmp_path, cfg_test):
    from rfi_r3 import catalog_round3 as cat3
    assert set(cat3.GENERATOR_MODULES) == {cfg_test["sets"][k]["generator"]["module"] for k in ("L", "H", "U")}
    for bad in ("data/liliao_large/loader.py", "data/hristov/loader.py", "src/rfi/catalog.py", "experiments/110_round3_test/r3_sets.py",
                "experiments/080_lockbox/run_regular_test.py"):
        with pytest.raises(cat3.SealRefusal) as e:
            cat3.load_generated(bad, "load")
        assert "Nothing was executed" in str(e.value), bad
    d = tmp_path / "data"
    d.mkdir()
    (d / "fake.py").write_text("raise RuntimeError('executed')\n")
    with pytest.raises(cat3.SealRefusal):
        cat3.load_generated(str(d / "fake.py"), "test_list")
    s = tmp_path / "sealed"
    s.mkdir()
    (s / "fake.py").write_text("raise RuntimeError('executed')\n")
    with pytest.raises(cat3.SealRefusal):
        cat3.load_generated(str(s / "fake.py"), "test_list")
    cat3.refuse_module_that_is_not_a_generator(ROOT / cat3.GENERATOR_MODULES[0])      # the registered modules pass the check


# ---------------------------------------------------------------------------------------------
# code-11: resume details
# ---------------------------------------------------------------------------------------------
def test_error_lines_are_dropped_through_a_file_beside(tmp_path):
    f = tmp_path / "x.jsonl"
    f.write_text('{"id": 1, "status": "ok"}\n{"id": 2, "status": "error"}\n{"id": 3, "status": "ok"}\n{"id": 4, "sta')
    assert RL.drop_error_lines(f) == 1
    assert [r["id"] for r in RL.read_jsonl(f)] == [1, 3] and f.read_text().count("\n") == 2
    assert not list(tmp_path.glob("*.rewrite_tmp"))
    before = f.stat().st_mtime_ns
    assert RL.drop_error_lines(f) == 0 and f.stat().st_mtime_ns == before          # nothing to drop: the file is not touched
    RL.log_start(tmp_path, "r3_run.py", "predict")
    RL.log_start(tmp_path, "r3_run.py", "predict")
    assert [r["stage"] for r in RL.read_jsonl(tmp_path / "stage_starts.jsonl")] == ["predict", "predict"]


def test_a_run_folder_keeps_one_manifest(tmp_path, cfg_reh):
    """leakage-16: a folder started under one manifest is not continued under another."""
    cfg_path = HERE / "config_rehearsal.json"
    sha = RL.sha256(cfg_path)
    RL.open_run_folder(tmp_path / "s", cfg_reh, cfg_path, sha, "dev_R4", "r3_run.py", {"phase": "test", "manifest_sha256": "a" * 64})
    RL.open_run_folder(tmp_path / "s", cfg_reh, cfg_path, sha, "dev_R4", "r3_run.py", {"phase": "test", "manifest_sha256": "a" * 64})
    with pytest.raises(SystemExit) as e:
        RL.open_run_folder(tmp_path / "s", cfg_reh, cfg_path, sha, "dev_R4", "r3_run.py", {"phase": "test", "manifest_sha256": "b" * 64})
    assert "another freeze manifest" in str(e.value)


def test_out_root_outside_the_campaign_folder_is_refused(tmp_path, cfg_reh):
    cfg = copy.deepcopy(cfg_reh)
    cfg["out_root"] = os.path.relpath(tmp_path, ROOT)
    f = tmp_path / "cfg.json"
    f.write_text(json.dumps(cfg))
    with pytest.raises(SystemExit) as e:
        RUN.main(["--config", str(f), "--set", "dev_R4", "--stage", "tables", "--workers", "1"])
    assert "REFUSED" in str(e.value) and "outside the campaign folder" in str(e.value)
    assert not (tmp_path / "dev_R4").exists()


# ---------------------------------------------------------------------------------------------
# the rehearsal on record ran the repaired code
# ---------------------------------------------------------------------------------------------
@pytest.mark.parametrize("name", ["dev_opened", "dev_R4", "dev_R3", "dev_L", "dev_H", "dev_U"])
def test_rehearsal_on_record_was_made_by_the_present_code(name):
    d = REH / name
    if not (d / "config_used.json").exists():
        pytest.skip("run the rehearsal first (README section 5)")
    used = json.loads((d / "config_used.json").read_text())
    now = RL.code_sha256()
    changed = sorted(k for k, v in now.items() if used["code_sha256"].get(k) != v and not k.endswith("config_round3.json"))
    assert changed == [], changed
    assert not used.get("code_changed_during_run")
    fixed = RL.check_predictions_fixed(d)
    line = next(s for s in RL.read_jsonl(d / "stages.jsonl") if s["stage"] == "neighbours")
    assert line["info"]["seal_checked_before_the_runs"] == fixed["seal"]
    starts = [s["stage"] for s in RL.read_jsonl(d / "stage_starts.jsonl")]
    ends = [s["stage"] for s in RL.read_jsonl(d / "stages.jsonl")]
    assert starts == ends                                               # every stage that started also ended: no kill, no resume


def test_negative_control_of_the_opened_family_ran_end_to_end():
    """code-7: label refused by the frozen worker -> label_direct linearly unstable -> no twist ->
    every radius 0 -> neighbour runs -> table -> the orbit-level statistic."""
    d = REH / "dev_opened"
    if not (d / "orbit_table.csv").exists():
        pytest.skip("run the rehearsal first (README section 5)")
    t = pd.read_csv(d / "orbit_table.csv")
    neg = t[t["group"] == "linearly_unstable"]
    assert len(neg) == 1 and neg["verdict"].iloc[0] == "unstable" and neg["verdict_equals_stored"].iloc[0] == 1
    assert neg["twist_status"].iloc[0] == "not_attempted_linearly_unstable" and neg["complete"].iloc[0] == 1
    assert float(neg["P"].iloc[0]) == 0.0 and float(neg["rho_S2"].iloc[0]) == 0.0 and neg["prediction_kind"].iloc[0] == "not_regular"
    assert "labeller A, rung 0" in neg["verdict_source"].iloc[0] and "label_direct" in neg["verdict_source"].iloc[0]
    rep = json.loads(next((d / "analysis").glob("r3_analysis_*.json")).read_text())
    assert rep["counts"]["negative_controls_scored"] == 1 and rep["counts"]["linearly_unstable"] == 1


# ---------------------------------------------------------------------------------------------
# after the last check before the freeze (notes/17_prefreeze_response.md)
# ---------------------------------------------------------------------------------------------
MADE_UP_WORKER = '''"""A made-up worker for tests of the job stages: no orbit, no integration."""
import os
import time


def work(job):
    if job.get("ends_its_process"):
        os._exit(1)
    if job.get("raises"):
        raise RuntimeError("made up")
    time.sleep(job.get("sleep", 0.0))
    return {"id": job["id"], "orbit": job["orbit"], "status": job.get("status", "completed"), "cpu_total": 0.0, "wall_seconds": 0.0}
'''


def _made_up_worker(tmp_path, monkeypatch):
    """The worker function lives in a module of its own under tmp_path, because the worker
    processes are started by "spawn" and import it by name."""
    import importlib
    d = tmp_path / "worker_module"
    d.mkdir()
    (d / "made_up_worker_of_a_test.py").write_text(MADE_UP_WORKER)
    monkeypatch.syspath_prepend(str(d))
    sys.modules.pop("made_up_worker_of_a_test", None)
    return importlib.import_module("made_up_worker_of_a_test")


def _made_up_jobs(n, sleep=0.0, **marks):
    return [{"id": f"job-{i:02d}", "orbit": "made-up-orbit", "sleep": sleep, **{k: True for k, at in marks.items() if at == i}} for i in range(n)]


def test_a_job_that_ends_its_worker_process_loses_only_itself(tmp_path, monkeypatch):
    """testpath-TP-1: the frozen job runner hands back every unfinished job of a pool whose worker
    process ended; run_lost_jobs_apart runs them again in pieces until only that job is lost."""
    from rfi import jobs
    work = _made_up_worker(tmp_path, monkeypatch).work
    todo = _made_up_jobs(12, sleep=0.25, ends_its_process=0, raises=7)      # jobs that take a moment, as neighbour runs do
    path = tmp_path / "records.jsonl"
    info = jobs.run(work, todo, path, workers=2)
    lost = set(info["failed_ids"])
    assert {"job-00", "job-07"} <= lost and len(lost) > 2                  # the frozen runner alone loses jobs that did nothing wrong
    again = jobs.run(work, todo, path, workers=2)                          # and a new start does not get them back
    assert len(again["failed_ids"]) > 2 and set(again["failed_ids"]) <= lost
    still = RUN.run_lost_jobs_apart(work, [j for j in todo if j["id"] in lost], path, 2)
    assert sorted(still) == ["job-00", "job-07"]
    assert sorted(r["id"] for r in RL.read_jsonl(path)) == sorted(j["id"] for j in todo if j["id"] not in ("job-00", "job-07"))
    assert RUN.run_lost_jobs_apart(work, [], path, 2) == []


def test_job_stage_counts_the_starts_that_ended_with_jobs_in_error(tmp_path, monkeypatch):
    """testpath-TP-1, -TP-2, -TP-5, coldread-F3: _run_jobs keeps every job but the one that ends
    its process, writes the end of the start into stages.jsonl with a mark, and reads an empty
    timing.csv of an earlier start without an error; after three such ends the stage is over and
    a test run refuses a fourth start."""
    mod = _made_up_worker(tmp_path, monkeypatch)
    monkeypatch.setattr(W, "neighbour_work", mod.work)
    out = tmp_path / "set"
    out.mkdir()
    (out / "timing.csv").write_text("\n")                              # what a start leaves in which no job finished
    ctx = {"out": out, "workers": 2, "name": "made_up", "cfg": {"phase": "test", "log_every": 500}, "sc": {}}
    todo = _made_up_jobs(10, sleep=0.25, ends_its_process=0)
    path = out / "neighbours.jsonl"
    for k in (1, 2, 3):
        assert RL.job_stage_state(out, "neighbours")["over"] is False
        RUN.require_stages_over(ctx, "neighbours")                     # not refused yet
        with pytest.raises(SystemExit) as e:
            RUN._run_jobs(ctx, todo, path, "made-up job stage", {"made-up-orbit": 10}, stage="neighbours")
        assert "run again" in str(e.value) and f"ended so: {k}" in str(e.value)
        assert len(RL.read_jsonl(path)) == 9                           # every job but the one that ends its process
        line = RL.read_jsonl(out / "stages.jsonl")[-1]
        assert line["stage"] == "neighbours" and line["workers"] == 2 and line["info"]["ended_with_jobs_in_error"] is True
        assert line["info"]["failed"] == 1 and line["info"]["jobs"] == 10
        assert RL.job_stage_state(out, "neighbours")["ended_with_jobs_in_error"] == k
    assert "measurement" in (out / "timing.csv").read_text().splitlines()[0]
    st = RL.job_stage_state(out, "neighbours")
    assert st == {"stage": "neighbours", "ended_without_error": 0, "ended_with_jobs_in_error": 3, "over": True}
    with pytest.raises(SystemExit) as e:                               # a fourth start of a test run
        RUN.require_stages_over(ctx, "neighbours")
    assert "REFUSED" in str(e.value) and "not started again" in str(e.value)
    RUN.require_stages_over(ctx, "tables")                             # the later stages go on
    RUN.require_stages_over(dict(ctx, cfg={"phase": RL.PHASE_DEV}), "neighbours")      # a rehearsal is not restricted
    # a start that ends without a job in error: no mark, the summary is returned
    out2 = tmp_path / "set2"
    out2.mkdir()
    s = RUN._run_jobs(dict(ctx, out=out2), _made_up_jobs(6), out2 / "neighbours.jsonl", "made-up job stage", {"made-up-orbit": 6}, stage="neighbours")
    assert s["failed"] == 0 and s["ran_now"] == 6 and "ended_with_jobs_in_error" not in s and not (out2 / "stages.jsonl").exists()


def test_order_of_the_stages_of_a_test_run(tmp_path):
    """coldread-F1, testpath-TP-8: in a test run the second measurement is started only after the
    main runs have ended, the re-check after both, the tables after every job stage of the set."""
    import time
    ctx = {"cfg": {"phase": "test", "recheck_tol": {"enabled": True}}, "sc": {"second_measurement": {"n_periods": 8000}},
           "out": tmp_path, "name": "made_up"}
    assert RUN.job_stages_of(ctx) == ["neighbours", "second", "recheck"]
    assert RUN.job_stages_of(dict(ctx, sc={})) == ["neighbours", "recheck"]
    assert RUN.job_stages_of(dict(ctx, sc={}, cfg={"phase": "test"})) == ["neighbours"]
    RUN.require_stages_over(ctx, "neighbours")
    for st in ("second", "recheck", "tables"):
        with pytest.raises(SystemExit) as e:
            RUN.require_stages_over(ctx, st)
        assert "REFUSED" in str(e.value) and "['neighbours'" in str(e.value)
    assert RUN.require_stages_over(dict(ctx, cfg=dict(ctx["cfg"], phase=RL.PHASE_DEV)), "tables") == {}
    RL.log_start(tmp_path, "r3_run.py", "neighbours", 5)               # a start alone does not count
    assert RL.read_jsonl(tmp_path / "stage_starts.jsonl")[-1]["workers"] == 5
    with pytest.raises(SystemExit):
        RUN.require_stages_over(ctx, "second")
    RL.log_stage(tmp_path, "r3_run.py", "neighbours", time.time(), {"failed": 0}, 5)
    RUN.require_stages_over(ctx, "second")
    with pytest.raises(SystemExit) as e:
        RUN.require_stages_over(ctx, "recheck")
    assert "['second']" in str(e.value)
    for k in range(RL.MAX_STARTS_THAT_END_WITH_JOBS_IN_ERROR):
        assert RL.job_stage_state(tmp_path, "second")["over"] is False
        RUN.require_stages_over(ctx, "second")
        RL.log_stage(tmp_path, "r3_run.py", "second", time.time(), {"failed": 2, "ended_with_jobs_in_error": True}, 5)
    assert RL.job_stage_state(tmp_path, "second")["over"] is True and RL.MAX_STARTS_THAT_END_WITH_JOBS_IN_ERROR == 3
    with pytest.raises(SystemExit) as e:
        RUN.require_stages_over(ctx, "second")
    assert "not started again" in str(e.value)
    RUN.require_stages_over(ctx, "recheck")
    with pytest.raises(SystemExit):
        RUN.require_stages_over(ctx, "tables")
    RL.log_stage(tmp_path, "r3_run.py", "recheck", time.time(), {"failed": 0}, 5)
    states = RUN.require_stages_over(ctx, "tables")
    assert all(s["over"] for s in states.values()) and list(states) == ["neighbours", "second", "recheck"]
    # the guards stand in the stages themselves
    src = (HERE / "r3_run.py").read_text()
    assert 'require_stages_over(ctx, stage_name)' in src and 'require_stages_over(ctx, "tables")' in src


def test_stage_analyse_stops_when_the_analysis_script_refused(tmp_path, monkeypatch, cfg_reh):
    """testpath-TP-4, repairs-R5: a refusal of r3_analyse.py is not the end of the stage analyse."""
    class Ended:
        returncode = 1
    monkeypatch.setattr(RUN.subprocess, "run", lambda *a, **k: Ended())
    ctx = {"cfg": cfg_reh, "cfg_path": HERE / "config_rehearsal.json", "name": "dev_R4", "seal": None, "out": tmp_path}
    with pytest.raises(SystemExit) as e:
        RUN.stage_analyse(ctx)
    assert "STOPPED" in str(e.value) and "return code 1" in str(e.value)
    Ended.returncode = 0
    assert RUN.stage_analyse(ctx) == {"ran": True, "returncode": 0}


def test_analysis_script_asks_for_the_manifest_when_it_is_called_directly(monkeypatch, cfg_test):
    """testpath-TP-3, repairs-R7: with a config of phase 'test' r3_analyse.py, called for one set or
    with --conclude, stops unless the round-3 manifest holds, and writes nothing. The test points
    the pipeline at a manifest name that does not exist, so that it runs the same before and after
    the freeze."""
    cfg_file = str(HERE / "config_round3.json")
    monkeypatch.setattr(RL, "MANIFEST", RL.RESULTS / "dev_checks" / f"no_such_manifest_of_a_test_{os.getpid()}.txt")
    out_root = ROOT / cfg_test["out_root"]
    before = sorted(str(p) for p in out_root.rglob("*")) if out_root.exists() else None
    for args in (["--conclude"], ["--set", "A", "--seal", "0" * 64], ["--set", "U", "--seal", "0" * 64]):
        with pytest.raises(SystemExit) as e:
            AN.main(["--config", cfg_file] + args)
        assert "REFUSED" in str(e.value) and "does not exist" in str(e.value), args
    assert (sorted(str(p) for p in out_root.rglob("*")) if out_root.exists() else None) == before
    src = (HERE / "r3_analyse.py").read_text()
    assert src.index("freeze_now = RL.check_freeze(cfg)") < src.index("if a.conclude:")


def test_guards_of_a_test_run_are_called_where_the_stages_run():
    """repairs-R3: the guard functions have tests of their own, but their USE in the stages had
    none (a stage that no longer called its guard passed every test). This case holds the calls in
    place by their source text: the seal given on the command line in the neighbour stages, the
    tables stage and the analysis; the predictions of all sets; the rules of a test run in main();
    the comparison of the orbit table with predictions.csv; the registered number of neighbours."""
    run = (HERE / "r3_run.py").read_text()
    body_nb = run[run.index("def stage_neighbours("):run.index("def stage_tables(")]
    assert "shas = check_predictions_fixed(out, require_seal(ctx, stage_name))" in body_nb
    assert "RL.check_all_sets_predicted(cfg)" in body_nb and "RL.check_freeze(cfg)" in body_nb
    assert "require_stages_over(ctx, stage_name)" in body_nb and 'RL.refuse_unfrozen([e["id"] for e in sel]' in body_nb
    body_tb = run[run.index("def stage_tables("):run.index("def stage_analyse(")]
    assert 'fixed = check_predictions_fixed(ctx["out"], require_seal(ctx, "tables"))' in body_tb and "fixed=fixed" in body_tb
    body_an = run[run.index("def stage_analyse("):run.index("def rules_of_a_test_run(")]
    assert 'if require_seal(ctx, "analyse"):' in body_an and 'cmd += ["--seal", ctx["seal"]]' in body_an and "if rc:" in body_an
    body_main = run[run.index("def main("):]
    assert "freeze = RL.check_freeze(cfg)" in body_main
    assert 'rules_of_a_test_run(cfg, a.stage, a.seal, name, a.manifest_sha256, freeze.get("manifest_sha256"))' in body_main
    assert body_main.index("rules_of_a_test_run(cfg") < body_main.index("RL.open_run_folder(")
    an = (HERE / "r3_analyse.py").read_text()
    body = an[an.index("def main("):]
    for piece in ('if cfg.get("phase") == "test" and not a.seal:', "fixed = _fixed_predictions(run, a.seal)",
                  '"orbit_table_against_predictions": _compare_with_predictions(run, table)',
                  'if cfg.get("phase") == "test" and planned != NEIGHBOURS_PER_RUNG:', "freeze_now = RL.check_freeze(cfg)"):
        assert piece in body, piece
