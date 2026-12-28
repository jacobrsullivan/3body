"""Experiment 137: tests of the run stages of the round-4 pipeline (r4_lib, r4_workers, r4_run,
r4_tables). DEVELOPMENT PHASE of round 4, 27 December 2026.

    .env/bin/python -B -m pytest experiments/137_round4_test/test_r4_stages.py -q -p no:cacheprovider

What is tested, and on what
    guards        made-up configs, made-up manifests and made-up job dicts. No list, label file or
                  pilot file of a round-4 test family is opened; a job that carries an id of a
                  round-4 list holds no orbit data and is refused before anything is computed.
    pure rules    the walk, the plan in force, the seal, the rung plan, the second decision point
                  of the cost rule, the tables: made-up inputs.
    development   a miniature rehearsal on a few orbits of the round-3 test set L (development
    orbits        data since LOGBOOK.md entry 24), written under a temporary folder: stage 1 with
                  both codes, the seal, the resume, the reuse of stored records, the tables; and
                  the two neighbour workers against stored round-3 records.
Nothing here writes under results/. The output roots of r4_lib are pointed at a temporary folder
inside the test process (the command line of r4_run.py cannot do that).
RFI_UNSEAL_LOCKBOX is never set here, so the guard on that variable is not exercised.
"""
from __future__ import annotations

import collections
import copy
import json
import math
import pathlib
import random
import sys

import pytest

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import r4_lib as RL  # noqa: E402
import r4_run as RUN  # noqa: E402
import r4_tables as T  # noqa: E402
import r4_workers as W  # noqa: E402

R3 = ROOT / "results" / "110_round3_test" / "test_run"
needs_round3_record = pytest.mark.skipif(not (R3 / "L" / "neighbours.jsonl").exists(),
                                         reason="the round-3 test record (development data) is not in this copy")
before_the_freeze = pytest.mark.skipif(RL.MANIFEST.exists(), reason="belongs to the time before the round-4 freeze")


def round4_config():
    return json.loads((HERE / "config_round4.json").read_text())


def rehearsal_config():
    return json.loads((HERE / "config_rehearsal.json").read_text())


def refused(func, *a, **k):
    with pytest.raises(SystemExit) as e:
        func(*a, **k)
    return str(e.value)


# ---------------------------------------------------------------------------------------------
# guard 1: a test run before the freeze
# ---------------------------------------------------------------------------------------------
@before_the_freeze
@pytest.mark.parametrize("stage", RUN.STAGES)
def test_every_stage_of_a_test_run_is_refused_while_no_manifest_exists(stage):
    args = ["--config", str(HERE / "config_round4.json"), "--stage", stage, "--manifest-sha256", "0" * 64, "--anchor", "0" * 64]
    if stage not in RUN.RUN_STAGES:
        args += ["--set", "K"]
    msg = refused(RUN.main, args)
    assert msg.startswith("REFUSED") and "ROUND4_FREEZE_MANIFEST.txt does not exist" in msg and "Nothing was computed" in msg
    assert not RL.TEST_ROOT.exists(), "a refused test run must write nothing"


def _made_up_freeze(tmp_path, monkeypatch, files=("a.txt", "b.txt"), in_logbook=True):
    """A made-up campaign corner: two files, a manifest that lists them, a logbook."""
    for f in files:
        (tmp_path / f).write_text("content of " + f + "\n")
    monkeypatch.setattr(RL, "ROOT", tmp_path)
    monkeypatch.setattr(RL, "MANIFEST", tmp_path / "ROUND4_FREEZE_MANIFEST.txt")
    monkeypatch.setattr(RL, "LOGBOOK", tmp_path / "LOGBOOK.md")
    monkeypatch.setattr(RL, "FREEZE_FILES", tuple(files))
    RL.MANIFEST.write_text("".join(f"{RL.sha256(tmp_path / f)}  {f}\n" for f in files))
    sha = RL.sha256(RL.MANIFEST)
    RL.LOGBOOK.write_text("entry 99: the manifest has SHA-256 `" + (sha if in_logbook else "not here") + "`\n")
    return sha


def test_the_freeze_holds_only_when_every_condition_holds(tmp_path, monkeypatch):
    sha = _made_up_freeze(tmp_path, monkeypatch)
    assert RL.freeze_state(sha)["holds"] is True
    # no checksum given; another checksum given
    assert "no --manifest-sha256" in " ".join(RL.freeze_state(None)["why"])
    assert "does not have the SHA-256 given" in " ".join(RL.freeze_state("1" * 64)["why"])
    # a listed file changed
    (tmp_path / "a.txt").write_text("changed\n")
    st = RL.freeze_state(sha)
    assert st["holds"] is False and "differ from the manifest" in " ".join(st["why"])
    (tmp_path / "a.txt").write_text("content of a.txt\n")
    assert RL.freeze_state(sha)["holds"] is True
    # a file of FREEZE_FILES that the manifest does not list
    monkeypatch.setattr(RL, "FREEZE_FILES", ("a.txt", "b.txt", "c.txt"))
    assert "not listed on the manifest" in " ".join(RL.freeze_state(sha)["why"])
    monkeypatch.setattr(RL, "FREEZE_FILES", ("a.txt", "b.txt"))
    # a malformed line
    text = RL.MANIFEST.read_text()
    RL.MANIFEST.write_text(text + "not a line of the manifest\n")
    st = RL.freeze_state(RL.sha256(RL.MANIFEST))
    assert st["holds"] is False and "do not have the form" in " ".join(st["why"])
    RL.MANIFEST.write_text(text)


def test_the_freeze_does_not_hold_when_its_checksum_is_not_in_the_logbook(tmp_path, monkeypatch):
    sha = _made_up_freeze(tmp_path, monkeypatch, in_logbook=False)
    st = RL.freeze_state(sha)
    assert st["holds"] is False and "does not stand in LOGBOOK.md" in " ".join(st["why"])
    RL.LOGBOOK.write_text("manifest " + sha + "\n")
    assert RL.freeze_state(sha)["holds"] is True
    assert RL.stands_in_logbook("abc") is False and RL.stands_in_logbook(None) is False


# ---------------------------------------------------------------------------------------------
# guard 2: the blind guard
# ---------------------------------------------------------------------------------------------
BLIND_PATHS = ["results/131_round4_families/lists/N1_test_records.json", "results/131_round4_families/lists/N2_pilot_records.json",
               "results/131_round4_families/labels/K_test_labels.jsonl", "results/131_round4_families/pilot_selection.json",
               "results/133_round4_pilot/pilot/ladder_result.json", "results/133_round4_pilot/pilot/N1/neighbours.jsonl",
               "results/130_round4_design/families/all_orbits_with_stability_computed.csv"]


@pytest.mark.parametrize("rel", BLIND_PATHS)
def test_no_file_of_a_test_family_is_opened_unless_the_freeze_holds(rel):
    assert RL.is_blind_path(ROOT / rel) and RL.is_blind_path(rel)
    for freeze in (None, {}, {"holds": False}, {"phase": RL.PHASE_DEV, "holds": False}):
        assert refused(RL.refuse_blind_path, ROOT / rel, freeze).startswith("REFUSED to open")
    assert RL.refuse_blind_path(ROOT / rel, {"holds": True}) == ROOT / rel      # only the path is handed back; nothing is opened


def test_paths_of_development_data_are_not_blind():
    for rel in ("results/110_round3_test/test_run/L/prep.jsonl", "results/133_round4_pilot/rehearsal_dev/x.json",
                "results/137_round4_test/rehearsal_dev/Kdev/prep.jsonl"):
        assert not RL.is_blind_path(ROOT / rel)


R4_IDS = ["r4n1-T0000", "r4n2-T0399", "r4n3-T1499", "r4k-T0000", "r4u4-T0199", "r4n1-P001", "r4n1-E000", "R4N2-T0001"]
DEV_IDS = ["lag111-T000", "hier114-T0000", "hpro114-T0000", "liliao_large:roadmap_case1:0.4300_1.5500"]


def test_no_id_of_a_round4_list_is_computed_on_unless_the_freeze_holds():
    for i in R4_IDS:
        assert RL.is_r4_id(i)
        assert refused(RL.refuse_r4_ids, DEV_IDS + [i], {"holds": False}).startswith("REFUSED")
        assert refused(RL.refuse_r4_ids, [i], None).startswith("REFUSED")
    assert RL.refuse_r4_ids(DEV_IDS, None) == 0
    assert RL.refuse_r4_ids(R4_IDS, {"holds": True}) == len(R4_IDS)


@before_the_freeze
@pytest.mark.parametrize("rid", ["r4n1-T0000", "r4k-T0003"])
def test_the_workers_refuse_an_id_of_a_round4_list(rid):
    """The job dicts are made up and hold no orbit: a worker that went on would fail on a missing
    key. Each worker refuses first."""
    with pytest.raises(RuntimeError, match="REFUSED"):
        RL.worker_guard(rid, None)
    with pytest.raises(RuntimeError, match="REFUSED"):
        RL.worker_guard(rid + "|iso|r0|k0", "0" * 64)
    with pytest.raises(RuntimeError, match="REFUSED"):
        W.label_work({"id": rid, "rec": {}, "cfg": {}})
    with pytest.raises(RuntimeError, match="REFUSED"):
        W.prep_work({"id": rid, "rec": {}, "cfg": {}, "S_bin": 1})
    row = W.predict_work({"id": rid, "set": "K", "prep": {"orb": {}}, "draw_index": 0, "n_periods": 2000, "mid": 1000})
    assert row["status"] == "error" and "REFUSED" in row["error"] and "P_R" not in row and "rho_S2" not in row
    job = {"id": rid + "|iso|r0|k0", "orb": {"id": rid}, "rho": 1e-3, "rho_index": 0, "k": 0, "cfg": {}, "mu": 1.0}
    for func in (W.neighbour_work, W.long_work):
        rec = func(dict(job))
        assert rec["status"] == "error" and "REFUSED" in rec["error"] and rec["horizons"] == {}


# ---------------------------------------------------------------------------------------------
# guard 3: the rehearsal; what a test config must hold
# ---------------------------------------------------------------------------------------------
def test_the_rehearsal_config_passes_and_names_no_round4_list():
    cfg = rehearsal_config()
    assert RL.check_rehearsal(cfg) is True
    fr = RL.check_freeze(cfg, None)
    assert fr["holds"] is False and fr["phase"] == RL.PHASE_DEV
    text = json.dumps(cfg["sets"])
    assert not any(d in text for d in RL.BLIND_DIRS)


def _change(cfg, f):
    c = copy.deepcopy(cfg)
    f(c)
    return c


@pytest.mark.parametrize("what, change", [
    ("a served list", lambda c: c["sets"]["Kdev"]["list"].update(source="served_list")),
    ("a stand-in from another folder", lambda c: c["sets"]["Kdev"]["list"].update(source_run="results/131_round4_families/lists")),
    ("a stand-in from the pilot folder", lambda c: c["sets"]["Kdev"]["list"].update(source_run="results/133_round4_pilot/pilot/N1")),
    ("another output root", lambda c: c.update(out_root="results/137_round4_test/test_run")),
    ("an output root outside", lambda c: c.update(out_root="results/999_elsewhere")),
    ("a ladder file of a pilot", lambda c: c["sets"]["N1dev"]["ladder"].update(source="pilot_ladder_file")),
    ("a reuse file elsewhere", lambda c: c["sets"]["Kdev"]["reuse"].update(neighbours="results/133_round4_pilot/pilot/N1/neighbours.jsonl")),
    ("a text that names a list folder", lambda c: c["sets"]["Kdev"].update(note="see results/131_round4_families/lists/K_test_records.json")),
    ("a text that names a round-4 id", lambda c: c["sets"]["Kdev"].update(note="like r4k-T0000")),
    # (review, stages lens) a path that names a blind folder only after it is resolved; a list file outside the rehearsal root
    ("a list file that resolves into a list folder", lambda c: c["sets"]["Kdev"]["list"].update(file="results/./131_round4_families/lists/K_test_records.json")),
    ("a list file that resolves into the pilot folder", lambda c: c["sets"]["Kdev"]["list"].update(file="results/137_round4_test/../133_round4_pilot/pilot/x.json")),
    ("a list file outside the rehearsal root", lambda c: c["sets"]["Kdev"]["list"].update(file="results/110_round3_test/test_run/L/selection.json")),
    ("a note with a path that resolves into a list folder", lambda c: c["sets"]["Kdev"].update(note="see results/x/../131_round4_families/labels/K_test_labels.jsonl here")),
    ("no rehearsal words", lambda c: c.pop("what_this_is")),
])
def test_a_rehearsal_config_that_leaves_the_development_stand_ins_is_refused(what, change):
    assert refused(RL.check_rehearsal, _change(rehearsal_config(), change)).startswith("REFUSED"), what


def _ready_test_config():
    """config_round4.json with made-up values in the places that are null before the freeze."""
    c = round4_config()
    for name in ("N1", "N2", "N3"):
        c["sets"][name]["t3"].update(band=0.05, words_ahead_and_behind_withdrawn=False)
        c["sets"][name]["ladder"]["sha256"] = "f" * 64
    c["sets"]["N1"]["gate"].update(met=True)
    # made-up figures of simulations S1, S2, S5 and made-up fixed readings: a test run refuses while they are null
    c["simulation_figures"].update({
        "S1": {"by_quota": {"64": {"sd": 0.05, "p_lo": 0.3, "p_hi": 0.6}, "48": {"sd": 0.06, "p_lo": None, "p_hi": None}}},
        "S2": {"clause": "made-up clause of simulation S2"},
        "S5": {"clause_K": None, "clause_C": None, "no_figure_by_the_rule_of_row_S5": {"K": 0.0005, "C": 0.931}}})
    rule = {"x": [["a", "id"]], "intercept": -2.0, "coefficients": [0.1]}
    c["fixed_readings"].update({"one_radius_from_all_development_families": 0.01,
                                "label_rule_fitted_on_pilot_orbits": {"N1": dict(rule), "N2": dict(rule), "N3": dict(rule)}})
    return c


def test_what_a_test_config_must_hold():
    assert RL.check_test_config(_ready_test_config()) is True
    cases = [lambda c: c["sets"]["N2"]["t3"].update(words_ahead_and_behind_withdrawn=None),
             lambda c: c["sets"]["N3"]["t3"].update(band=None),
             lambda c: c["sets"]["N1"]["gate"].update(met=None),
             lambda c: c["sets"]["K"].update(reuse={"neighbours": "x"}),
             lambda c: c["sets"]["N2"]["hierarchy"].update(stand_in={"hierarchical": {}}),
             lambda c: c["sets"]["K"]["list"].update(stand_in_labels=[]),
             lambda c: c["sets"]["K"]["list"].update(source="development_stand_in"),
             lambda c: c.update(rehearsal={}),
             lambda c: c.update(out_root="results/137_round4_test/rehearsal_dev")]
    for ch in cases:
        assert refused(RL.check_test_config, _change(_ready_test_config(), ch)).startswith("REFUSED")
    # the words of T3 withdrawn: the band may then be null
    ok = _change(_ready_test_config(), lambda c: c["sets"]["N1"]["t3"].update(band=None, words_ahead_and_behind_withdrawn=True))
    assert RL.check_test_config(ok) is True
    # (review, blindness-and-sims lens, major) the figures that fixed sentences carry and the fixed readings: a test run
    # is refused while one that a set in the plan needs is null
    for ch, piece in [(lambda c: c["simulation_figures"].update(S1=None), "simulation_figures.S1.by_quota.64.sd"),
                      (lambda c: c["simulation_figures"]["S1"]["by_quota"].pop("64"), "simulation_figures.S1.by_quota.64.sd"),
                      (lambda c: c["simulation_figures"]["S1"]["by_quota"]["64"].update(sd=None), "simulation_figures.S1.by_quota.64.sd"),
                      (lambda c: c["simulation_figures"]["S1"]["by_quota"]["64"].update(p_lo=None), "both null"),
                      (lambda c: c["simulation_figures"].update(S2=None), "simulation_figures.S2.clause"),
                      (lambda c: c["simulation_figures"].update(S2={"clause": " "}), "simulation_figures.S2.clause"),
                      (lambda c: c["simulation_figures"].update(S5=None), "no_figure_by_the_rule_of_row_S5.K"),
                      (lambda c: c["simulation_figures"].update(S5={"clause_K": None, "clause_C": None}), "no_figure_by_the_rule_of_row_S5.C"),
                      (lambda c: c["fixed_readings"].update(one_radius_from_all_development_families=None), "one_radius_from_all_development_families"),
                      (lambda c: c["fixed_readings"]["label_rule_fitted_on_pilot_orbits"].update(N3=None), "label_rule_fitted_on_pilot_orbits.N3"),
                      (lambda c: c["fixed_readings"]["label_rule_fitted_on_pilot_orbits"]["N2"].update(coefficients=[0.1, 0.2]), "label_rule_fitted_on_pilot_orbits.N2")]:
        msg = refused(RL.check_test_config, _change(_ready_test_config(), ch))
        assert msg.startswith("REFUSED: the config of the test lacks entries") and piece in msg and "Nothing was computed" in msg, (piece, msg)
    # a figure for a quota of 48 is asked for only when a set is run at 48 (cut 5); a clause in the place of "no figure"
    c = _ready_test_config()
    c["simulation_figures"]["S1"]["by_quota"].pop("48")
    c["simulation_figures"]["S5"] = {"clause_K": "a figure", "clause_C": "a figure"}
    assert RL.check_test_config(c) is True
    c["cost_rule"]["cuts_applied_before_the_freeze"] = [{"cut": i, "projected_cpu_hours": 250.0} for i in (1, 2, 3, 4, 5)]
    assert "simulation_figures.S1.by_quota.48.sd" in refused(RL.check_test_config, c)
    # the gate not met (LOGBOOK.md entry 30): the slot {criterion} must have a form of lock section 6; the label rule of
    # N1 and the S1 figure for N1 are then not asked for, and with cut 2 the figure of bar C is not asked for either
    gate = _ready_test_config()
    gate["sets"]["N1"]["gate"].update(met=False, criterion_text="criterion b: 19 of 768, fails from 16")
    gate["fixed_readings"]["label_rule_fitted_on_pilot_orbits"]["N1"] = None
    assert RL.check_test_config(gate) is True
    for text in (None, "", "criterion b (typed by hand)", "criterion b: 15 of 768, fails from 16", "criterion e: 2 of 768, fails from 2"):
        msg = refused(RL.check_test_config, _change(gate, lambda c: c["sets"]["N1"]["gate"].update(criterion_text=text)))
        assert "does not have a form that lock section 6 fixes for the slot {criterion}" in msg, text
    for text in ("criterion a: 1 of 768, fails from 1; criterion e: 2 of 192, fails from 2", RL.GATE_RUNS_DID_NOT_END,
                 "criterion b on the 16 in-scope pilot orbits: 1,200 of 6,144, fails from 123"):
        assert RL.check_test_config(_change(gate, lambda c: c["sets"]["N1"]["gate"].update(criterion_text=text))) is True
    # the two halves hold the same whole numbers of the gate and the same forms (they import nothing from each other)
    import r4_sentences as TS
    assert (TS.GATE_LIMITS, TS.GATE_B16, TS.GATE_RUNS_DID_NOT_END) == (RL.GATE_LIMITS, RL.GATE_B16, RL.GATE_RUNS_DID_NOT_END)
    for text in ("criterion b: 19 of 768, fails from 16", "criterion b: 15 of 768, fails from 16", "x", None, "criterion d: 8 of 768, fails from 8; criterion c: 8 of 768, fails from 8"):
        assert (RL.gate_criterion_text_problem(text) is None) == (TS.criterion_text_problem(text) is None)
    # as the config stands on 27 December 2026 (nulls not filled) a test run is refused even with a freeze
    if any(sc.get("t3", {}).get("words_ahead_and_behind_withdrawn") is None for sc in round4_config()["sets"].values() if "t3" in sc):
        assert refused(RL.check_test_config, round4_config()).startswith("REFUSED")


def test_the_stage_standins_and_a_stand_in_hierarchy_belong_to_the_rehearsal():
    msg = refused(RUN.stage_standins, {"cfg": _ready_test_config(), "name": "K"})
    assert "belongs to the rehearsal" in msg
    assert refused(RL.ladder_of, rehearsal_config() | {"sets": {"X": {"ladder": {"source": "pilot_ladder_file"}}}}, "X", None).startswith("REFUSED")


def test_a_ladder_file_of_a_pilot_is_not_read_without_the_freeze():
    cfg = _ready_test_config()
    for freeze in (None, {"holds": False}):
        assert refused(RL.ladder_of, cfg, "N2", freeze).startswith("REFUSED to open")
    cfg["sets"]["N2"]["ladder"]["sha256"] = None
    assert "is not entered in the config" in refused(RL.ladder_of, cfg, "N2", {"holds": True})
    lad = RL.ladder_of(cfg, "K", None)
    assert lad["source"] == "config" and len(lad["rho_ladder"]) == 17 and lad["rho_ladder"][0] == 1e-5
    assert len(RL.ladder_of(cfg, "U4", None)["rho_ladder"]) == 23


# ---------------------------------------------------------------------------------------------
# guard 5: one config, one manifest, one anchor per folder
# ---------------------------------------------------------------------------------------------
def test_a_folder_started_under_one_config_manifest_or_anchor_refuses_another(tmp_path):
    cfg = rehearsal_config()
    out = tmp_path / "Kdev"
    fr = {"holds": False, "manifest_sha256": None}
    RL.open_run_folder(out, cfg, HERE / "config_rehearsal.json", "c" * 64, "Kdev", "t", fr)
    RL.open_run_folder(out, cfg, HERE / "config_rehearsal.json", "c" * 64, "Kdev", "t", fr, anchor_sha="a" * 64)
    assert RL.read_json(out / "config_used.json")["what_this_is"] == RL.REHEARSAL_WORDS
    assert "another config" in refused(RL.open_run_folder, out, cfg, HERE / "config_rehearsal.json", "d" * 64, "Kdev", "t", fr)
    assert "another freeze manifest" in refused(RL.open_run_folder, out, cfg, HERE / "config_rehearsal.json", "c" * 64, "Kdev", "t",
                                                {"manifest_sha256": "m" * 64})
    assert "another anchor" in refused(RL.open_run_folder, out, cfg, HERE / "config_rehearsal.json", "c" * 64, "Kdev", "t", fr, "b" * 64)
    # a start without --anchor keeps the anchor of the folder
    RL.open_run_folder(out, cfg, HERE / "config_rehearsal.json", "c" * 64, "Kdev", "t", fr)
    assert RL.read_json(out / "config_used.json")["anchor_sha256"] == "a" * 64


# ---------------------------------------------------------------------------------------------
# the walk
# ---------------------------------------------------------------------------------------------
def reference_walk(roles, quota, limits):
    """The walk of lock section 4.1, written apart from the code under test (after the counting
    script of experiment 131): one pass in draw order."""
    take = {g: [] for g in quota}
    for i, r in enumerate(roles, start=1):
        if r in quota and len(take[r]) < quota[r]:
            take[r].append(i - 1)
        waited = [g for g in quota if g not in limits or i < limits[g]]
        if all(len(take[g]) >= quota[g] for g in waited):
            return i, take
    return None, take


def test_the_walk_equals_a_reference_on_made_up_lists():
    rng = random.Random(20270104)
    kinds = [None, None, "deciding", "deciding", "linearly_unstable", "hierarchical_in_scope"]
    n_stop = n_end = 0
    for _ in range(4000):
        n = rng.randint(0, 60)
        roles = [rng.choice(kinds) for _ in range(n)]
        quota = {"deciding": rng.randint(1, 12), "linearly_unstable": rng.randint(0, 4)}
        limits = {}
        if rng.random() < 0.7:
            limits["linearly_unstable"] = rng.randint(0, 70)
        if rng.random() < 0.5:
            quota["hierarchical_in_scope"] = rng.randint(1, 5)
            limits["hierarchical_in_scope"] = 0
        got_n, got_taken = RUN.walk_stop(roles, quota, limits)
        want_n, want_take = reference_walk(roles, quota, limits)
        if quota["deciding"] == 0 or all(q == 0 or (g in limits and limits[g] == 0) for g, q in quota.items()):
            continue                                    # a walk that waits for nothing stops before the first candidate
        assert got_n == want_n, (roles, quota, limits)
        if want_n is not None:
            n_stop += 1
            assert {g: v for g, v in got_taken.items() if v} == {g: len(v) for g, v in want_take.items() if v}
        else:
            n_end += 1
    assert n_stop > 500 and n_end > 500


def test_the_walk_takes_hierarchical_members_when_met_and_never_waits_for_them():
    quota = {"deciding": 3, "linearly_unstable": 1, "hierarchical_in_scope": 2}
    limits = {"linearly_unstable": 5, "hierarchical_in_scope": 0}
    h, d, u = "hierarchical_in_scope", "deciding", "linearly_unstable"
    # the linearly unstable orbit comes within its search limit: the walk waits for it
    assert RUN.walk_stop([d, h, d, d, u, h, h], quota, limits) == (5, {d: 3, h: 1, u: 1})
    # none within the earliest 5 candidates: the walk stops when the limit is reached and the deciding quota is full
    assert RUN.walk_stop([d, h, None, d, h, h, d, u], quota, limits) == (7, {d: 3, h: 2})
    # the list ends first
    assert RUN.walk_stop([d, h, d], quota, limits)[0] is None


def test_groups_and_roles_from_the_orbit_alone():
    ok_prep = {"status": "ok", "refine": {"meets_bound": True}}
    g = RUN.group_of
    assert g({"closure_state": "not_built"}, None, None) == "not_built"
    assert g({"closure_state": "not_closed"}, None, None) == "not_closed"
    c = {"closure_state": "closed_as_generated"}
    assert g(c, None, None) == "prep_failed" and g(c, {"status": "error"}, None) == "prep_failed"
    assert g({"closure_state": "closed_by_preparation"}, {"status": "ok", "refine": {"meets_bound": False}}, None) == "not_closed"
    assert g(c, ok_prep, None) == "predict_failed" and g(c, ok_prep, {"status": "error"}) == "predict_failed"
    assert g(c, ok_prep, {"status": "ok", "in_scope": 1, "linearly_stable": 1}) == "in_scope"
    assert g(c, ok_prep, {"status": "ok", "in_scope": 0, "out_of_scope_only_turns": 1, "linearly_stable": 1}) == "short_horizon"
    assert g(c, ok_prep, {"status": "ok", "in_scope": 0, "out_of_scope_only_turns": 0, "linearly_stable": 1}) == "out_of_scope_other"
    assert g(c, ok_prep, {"status": "ok", "in_scope": 0, "out_of_scope_only_turns": 0, "linearly_stable": 0}) == "linearly_unstable"
    assert g(c, ok_prep, {"status": "ok", "in_scope": 0, "out_of_scope_only_turns": 0, "linearly_stable": None}) == "undecided"
    r = RUN.role_of
    assert r("in_scope", "N1", None) == "deciding" and r("in_scope", "N2", False) == "deciding"
    assert r("in_scope", "N2", True) == "hierarchical_in_scope" and r("linearly_unstable", "N2", True) == "linearly_unstable"
    for grp in ("short_horizon", "out_of_scope_other", "undecided", "not_closed", "not_built", "prep_failed", "predict_failed"):
        assert r(grp, "N3", None) is None
    with pytest.raises(SystemExit):
        r("in_scope", "N2", None)


# ---------------------------------------------------------------------------------------------
# the plan in force (the cuts, the gate)
# ---------------------------------------------------------------------------------------------
def _with_cuts(n, gate=True):
    c = round4_config()
    c["cost_rule"]["cuts_applied_before_the_freeze"] = [{"cut": i, "projected_cpu_hours": 300.0 - i} for i in range(1, n + 1)]
    c["sets"]["N1"]["gate"]["met"] = gate
    return c


def test_the_plan_in_force_follows_the_registered_order_of_cuts():
    p = RL.effective_plan(_with_cuts(0))["sets"]
    assert [p[s]["quota"]["deciding"] for s in ("N1", "N2", "N3", "K", "U4")] == [64, 64, 64, 32, 32]
    assert [p[s]["condition_1_min_deciding_scored"] for s in ("N1", "N2", "N3", "K", "U4")] == [40, 40, 40, 20, 20]
    assert [p[s]["horizon_first_n"] for s in ("N1", "N2", "N3", "K", "U4")] == [8, 24, 24, 0, 0]
    assert p["N1"]["n_periods_long"] == 8000 and p["N1"]["horizons"] == [2000, 4000, 8000]
    assert p["N2"]["n_periods_long"] == 32000 and p["N3"]["horizons"] == [2000, 4000, 8000, 16000, 32000]
    assert p["N2"]["quota"] == {"deciding": 64, "linearly_unstable": 8, "hierarchical_in_scope": 16}
    assert p["N2"]["search_limits"] == {"linearly_unstable": 400, "hierarchical_in_scope": 0}
    assert [p[s]["search_limits"]["linearly_unstable"] for s in ("N1", "N3", "K", "U4")] == [320, 100, 40, 160]
    assert all(p[s]["run"] for s in p)
    p = RL.effective_plan(_with_cuts(1))["sets"]
    assert p["N1"]["horizon_first_n"] == 0 and p["N1"]["n_periods_long"] is None and p["N2"]["horizon_first_n"] == 24 and p["U4"]["run"]
    p = RL.effective_plan(_with_cuts(2))["sets"]
    assert (p["U4"]["run"], p["U4"]["why_not_run"]) == (False, "cut 2") and p["N2"]["horizon_first_n"] == 24
    p = RL.effective_plan(_with_cuts(3))["sets"]
    assert (p["N2"]["horizon_first_n"], p["N3"]["horizon_first_n"]) == (16, 16) and p["N1"]["quota"]["deciding"] == 64
    p = RL.effective_plan(_with_cuts(4))["sets"]
    assert (p["N1"]["quota"]["deciding"], p["N1"]["condition_1_min_deciding_scored"]) == (48, 30) and p["N3"]["quota"]["deciding"] == 64
    p = RL.effective_plan(_with_cuts(5))["sets"]
    assert (p["N3"]["quota"]["deciding"], p["N3"]["condition_1_min_deciding_scored"]) == (48, 30)
    assert p["N2"]["quota"]["deciding"] == 64 and p["K"]["quota"]["deciding"] == 32


def test_a_gap_in_the_cuts_and_a_gate_that_is_not_met():
    c = round4_config()
    c["cost_rule"]["cuts_applied_before_the_freeze"] = [{"cut": 3, "projected_cpu_hours": 250.0}]
    assert "registered order" in refused(RL.effective_plan, c)
    c["cost_rule"]["cuts_applied_before_the_freeze"] = [{"cut": 1}]
    assert "projected_cpu_hours" in refused(RL.effective_plan, c)
    p = RL.effective_plan(_with_cuts(0, gate=False))["sets"]
    assert (p["N1"]["run"], p["N1"]["why_not_run"]) == (False, "gate") and p["N2"]["run"]


def test_a_set_that_is_not_run_gets_not_run_json_and_nothing_else(tmp_path):
    cfg = rehearsal_config()
    obj = RL.write_not_run(cfg, tmp_path / "U4dev", "U4dev", "cut 2")
    assert [p.name for p in (tmp_path / "U4dev").iterdir()] == ["not_run.json"]
    assert obj["why"] == "cut 2" and obj["what_this_is"] == RL.REHEARSAL_WORDS
    RL.write_not_run(cfg, tmp_path / "U4dev", "U4dev", "cut 2")              # a second start changes nothing
    assert "says something else" in refused(RL.write_not_run, cfg, tmp_path / "U4dev", "U4dev", "gate")
    (tmp_path / "U4dev" / "prep.jsonl").write_text("")
    assert "holds other files" in refused(RL.write_not_run, cfg, tmp_path / "U4dev", "U4dev", "cut 2")
    # cut 2 in a rehearsal config: set_state says so without reading a ladder
    cfg["cost_rule"]["cuts_applied_before_the_freeze"] = [{"cut": 1, "projected_cpu_hours": 210.0}, {"cut": 2, "projected_cpu_hours": 204.0}]
    assert RL.set_state(cfg, "U4dev", None)[:2] == (False, "cut 2") and RL.set_state(cfg, "Kdev", None)[0] is True
    cfg["sets"]["N1dev"]["gate"]["met"] = False
    assert "holds a ladder" in refused(RL.set_state, cfg, "N1dev", None)


# ---------------------------------------------------------------------------------------------
# the seal and the anchor, on a made-up folder
# ---------------------------------------------------------------------------------------------
LADDER = [0.001, 0.00178, 0.00316, 0.00562, 0.01, 0.0178, 0.0316, 0.0562, 0.1, 0.178]


def made_up_folder(out, name="Xdev", ids=("dev-a", "dev-b", "dev-c"), ladder=LADDER, horizon=("dev-a", "dev-b")):
    """A set folder with made-up stage-1 files (no orbit was computed) and its seal."""
    out.mkdir(parents=True, exist_ok=True)
    prep, pred, entries = [], [], []
    for n, i in enumerate(ids):
        prep.append({"id": i, "status": "ok", "refine": {"meets_bound": True},
                     "orb": {"id": i, "masses": [0.9, 0.06, 0.04], "state0": [0.1 * n] * 12, "period": 6.0 + n, "relative_rotation": 0.0,
                             "ell": 1.0, "u": 1.0, "cpu_per_period": 0.001 * (n + 1)},
                     "twist": {"status": "ok", "omega": [0.11, 0.23], "sigma": [1, 1], "tau": [[1.0, 0.5], [0.5, 2.0]],
                               "action_unit": 1.5, "tau_err_rel": 1e-9}})
        pred.append({"id": i, "status": "ok", "mu": 1.0, "K": 1, "m_1": 0, "m_2": 0, "turns_band": "more than 40",
                     "P_R": 0.01 * (n + 1), "P_V": 0.012 * (n + 1), "prediction_kind": "radius"})
        entries.append({"id": i, "draw_index": n, "selected": True, "selection_index": n, "group": "in_scope", "role": "deciding",
                        "horizon_rank": horizon.index(i) if i in horizon else None})
    (out / "prep.jsonl").write_text("".join(json.dumps(r) + "\n" for r in prep))
    (out / "predict.jsonl").write_text("".join(json.dumps(r) + "\n" for r in pred))
    RL.write_json(out / "selection.json", {"set": name, "entries": entries, "ladder": {"rho_ladder": list(ladder), "source": "config",
                                                                                      "file": None, "sha256": None}})
    cols = ["set", "orbit_id", "mu", "P_R", "P_V", "turns_band"]
    (out / "predictions.csv").write_text(RL.csv_text(cols, [{"set": name, "orbit_id": r["id"], **r} for r in pred]))
    (out / "second_input.jsonl").write_text("".join(json.dumps({"id": i}) + "\n" for i in ids))
    (out / "second_code.csv").write_text("id,status\n" + "".join(f"{i},radius\n" for i in ids))
    shas = RL.seal_checksums(out, name)
    (out / "predictions.sha256").write_text(RL.seal_lines(shas) + f"# seal: {RL.seal_of(shas)}\n")
    return shas


def test_the_seal_is_the_checksum_of_nine_lines_and_covers_every_input(tmp_path):
    import hashlib
    cfg = rehearsal_config()
    out = tmp_path / "Xdev"
    shas = made_up_folder(out)
    lines = [ln for ln in (out / "predictions.sha256").read_text().splitlines() if not ln.startswith("#")]
    assert len(lines) == 9 and [ln.split("  ", 1)[1] for ln in lines] == list(RL.SEAL_NAMES)
    assert RL.SEAL_NAMES[6:] == (RL.RULE_LIBRARY, RL.SECOND_CODE, RL.RULE_TEXT)
    fixed = RL.check_seal(out, "Xdev", cfg)
    assert fixed["seal"] == hashlib.sha256(("\n".join(lines) + "\n").encode()).hexdigest() == RL.seal_of(shas)
    assert shas["ladder"] == hashlib.sha256((json.dumps({"set": "Xdev", "rho_ladder": LADDER, "n_neighbours": 32, "n_periods": 2000,
                                                         "mid": 1000}, sort_keys=True) + "\n").encode()).hexdigest()
    base = RL.prediction_inputs_digest(out)
    assert base == shas["prediction_inputs_of_selected_orbits"]
    prep_text, pred_text = (out / "prep.jsonl").read_text(), (out / "predict.jsonl").read_text()

    def with_prep(f):
        rows = [json.loads(ln) for ln in prep_text.splitlines()]
        f(rows[1])
        (out / "prep.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        d = RL.prediction_inputs_digest(out)
        (out / "prep.jsonl").write_text(prep_text)
        return d

    def with_pred(f):
        rows = [json.loads(ln) for ln in pred_text.splitlines()]
        f(rows[2])
        (out / "predict.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        d = RL.prediction_inputs_digest(out)
        (out / "predict.jsonl").write_text(pred_text)
        return d

    # the six inputs that the round-3 seal did not cover, and the reference state
    assert with_prep(lambda r: r["twist"]["omega"].__setitem__(0, 0.1100000001)) != base
    assert with_prep(lambda r: r["twist"]["sigma"].__setitem__(1, -1)) != base
    assert with_prep(lambda r: r["twist"]["tau"][0].__setitem__(1, 0.5000001)) != base
    assert with_prep(lambda r: r["twist"].__setitem__("action_unit", 1.5000001)) != base
    assert with_prep(lambda r: r["orb"]["state0"].__setitem__(3, 0.1000001)) != base
    assert with_pred(lambda r: r.__setitem__("K", 2)) != base
    assert with_pred(lambda r: r.__setitem__("m_1", 1)) != base
    assert with_pred(lambda r: r.__setitem__("mu", 1.0000001)) != base
    # what the seal leaves out on purpose: run times and diagnostics that no later step reads
    assert with_prep(lambda r: r["orb"].__setitem__("cpu_per_period", 9.9)) == base
    assert with_prep(lambda r: r["twist"].__setitem__("tau_err_rel", 1e-3)) == base
    assert with_pred(lambda r: r.__setitem__("cpu_predict", 99.0)) == base
    # a changed file is noticed, line by line
    for fname in RL.SEAL_FILES_IN_FOLDER:
        text = (out / fname).read_text()
        (out / fname).write_text(text + " ")
        assert fname in refused(RL.check_seal, out, "Xdev", cfg)
        (out / fname).write_text(text)
    (out / "prep.jsonl").write_text(prep_text.replace("0.23", "0.24"))
    assert "prediction_inputs_of_selected_orbits" in refused(RL.check_seal, out, "Xdev", cfg)
    (out / "prep.jsonl").write_text(prep_text)
    assert RL.check_seal(out, "Xdev", cfg)["seal"] == fixed["seal"]
    assert "does not exist" in refused(RL.check_seal, tmp_path / "nothing", "Xdev", cfg)


def test_in_a_test_run_stage_2_needs_the_seal_and_the_anchor_in_the_logbook(tmp_path, monkeypatch):
    """Made-up folder, made-up manifest and logbook. The config says phase 'test'."""
    cfg = _ready_test_config()
    out = tmp_path / "run" / "K"
    shas = made_up_folder(out, name="K")
    seal = RL.seal_of(shas)
    monkeypatch.setattr(RL, "LOGBOOK", tmp_path / "LOGBOOK.md")
    RL.LOGBOOK.write_text("entry 98: the freeze\n")
    freeze = {"holds": True, "manifest_sha256": "e" * 64, "entries": RL.rule_file_checksums()}
    msg = refused(RL.check_seal, out, "K", cfg, freeze)
    assert "does not stand in LOGBOOK.md" in msg and seal in msg
    # lines 7 to 9 against the manifest
    assert "not the checksums of the manifest" in refused(RL.check_seal, out, "K", cfg, dict(freeze, entries={}))
    RL.LOGBOOK.write_text(f"entry 99: seal of set K `{seal}`\n")
    assert RL.check_seal(out, "K", cfg, freeze)["seal"] == seal
    # the anchor
    root = tmp_path / "run"
    anc = {"manifest_sha256": "e" * 64, "config_sha256": "c" * 64, "seals": {"K": seal}, "sets_not_run": {"U4": "cut 2"}, "written": "x"}
    assert "does not exist" in refused(RL.check_anchor, cfg, "c" * 64, root, "a" * 64, freeze)
    RL.write_json(RL.anchor_file(root), anc)
    a_sha = RL.sha256(RL.anchor_file(root))
    assert "needs --anchor" in refused(RL.check_anchor, cfg, "c" * 64, root, None, freeze)
    assert "does not have the SHA-256 given" in refused(RL.check_anchor, cfg, "c" * 64, root, "a" * 64, freeze)
    assert "another config" in refused(RL.check_anchor, cfg, "d" * 64, root, a_sha, freeze)
    assert "another manifest" in refused(RL.check_anchor, cfg, "c" * 64, root, a_sha, dict(freeze, manifest_sha256="f" * 64))
    assert "does not stand in LOGBOOK.md" in refused(RL.check_anchor, cfg, "c" * 64, root, a_sha, freeze)
    RL.LOGBOOK.write_text(f"entry 99: seal of set K `{seal}`; anchor `{a_sha}`\n")
    got = RL.check_anchor(cfg, "c" * 64, root, a_sha, freeze)
    assert got["sha256"] == a_sha
    assert RL.check_set_in_anchor(got, "K", seal) and RL.check_set_in_anchor(got, "U4", None)
    assert "not the one in seals_anchor.json" in refused(RL.check_set_in_anchor, got, "K", "0" * 64)
    assert "does not list it as not run" in refused(RL.check_set_in_anchor, got, "K", None)


def test_stage_logs_and_the_chain_carry_the_rehearsal_words(tmp_path):
    cfg = rehearsal_config()
    RL.log_start(cfg, tmp_path, "t", "neighbours", 3, "Kdev")
    import time
    RL.log_stage(cfg, tmp_path, "t", "neighbours", time.time(), {"jobs": 1}, 3, "Kdev")
    (tmp_path / "neighbours.jsonl").write_text('{"id": "x"}\n')
    RL.append_chain(cfg, tmp_path, "Kdev", "neighbours", tmp_path / "neighbours.jsonl")
    for f in ("stage_starts.jsonl", "stages.jsonl", "chain.jsonl"):
        rows = RL.read_jsonl(tmp_path / f)
        assert len(rows) == 1 and "rehearsal" in rows[0]["what_this_is"], f
    ch = RL.read_jsonl(tmp_path / "chain.jsonl")[0]
    assert ch["sha256"] == RL.sha256(tmp_path / "neighbours.jsonl") and ch["n_records"] == 1 and ch["stage"] == "neighbours"
    # a test run writes no such key
    t = _ready_test_config()
    RL.log_start(t, tmp_path / "t", "t", "neighbours") if (tmp_path / "t").mkdir() is None else None
    assert "what_this_is" not in RL.read_jsonl(tmp_path / "t" / "stage_starts.jsonl")[0]


def test_a_job_stage_is_over_after_one_clean_end_or_three_ends_with_jobs_in_error(tmp_path):
    cfg = rehearsal_config()
    import time
    assert RL.job_stage_state(tmp_path, "long")["over"] is False
    for n in (1, 2):
        RL.log_stage(cfg, tmp_path, "t", "long", time.time(), {"ended_with_jobs_in_error": True})
        assert RL.job_stage_state(tmp_path, "long") == {"stage": "long", "ended_without_error": 0, "ended_with_jobs_in_error": n, "over": False}
    RL.log_stage(cfg, tmp_path, "t", "long", time.time(), {"ended_with_jobs_in_error": True})
    assert RL.job_stage_state(tmp_path, "long")["over"] is True
    RL.log_stage(cfg, tmp_path, "t", "recheck", time.time(), {"jobs": 4})
    assert RL.job_stage_state(tmp_path, "recheck")["over"] is True and RL.job_stage_state(tmp_path, "neighbours")["over"] is False


# ---------------------------------------------------------------------------------------------
# formats and strata
# ---------------------------------------------------------------------------------------------
def test_csv_cells():
    import numpy as np
    c = RL.csv_cell
    assert [c(None), c(float("nan")), c(True), c(False), c(3), c(np.int64(4)), c("a,b")] == ["", "", "1", "0", "3", "4", "a,b"]
    assert c(0.1) == "0.10000000000000001" and c(float("inf")) == "inf" and c(1.0) == "1" and float(c(1 / 3)) == 1 / 3
    text = RL.csv_text(["a", "b", "c"], [{"a": 1, "b": "x,y"}, {"a": 0.5, "c": None}])
    assert text == 'a,b,c\n1,"x,y",\n0.5,,\n'
    assert RL.jsonable({"x": float("nan"), "y": float("inf"), "z": np.float64(2.0)}) == {"x": None, "y": float("inf"), "z": 2.0}


def test_bands_and_strata_of_the_five_sets():
    b = W.band_of
    n1 = round4_config()["sets"]["N1"]["strata"]["c_band"]
    assert [b(v, n1["edges"], n1["levels"]) for v in (0.15, 0.2999, 0.30, 0.44, 0.45, 0.6)] == [
        "below 0.30", "below 0.30", "0.30 to 0.45", "0.30 to 0.45", "above 0.45", "above 0.45"]
    k = round4_config()["sets"]["K"]["strata"]["beta_band"]
    assert [b(v, k["edges"], k["levels"]) for v in (0.08, 0.1, 0.12, 0.1201, 1.2)] == ["0.08 to 0.12"] * 3 + ["the rest"] * 2
    u = round4_config()["sets"]["U4"]["strata"]["X_band"]
    assert [b(v, u["edges"], u["levels"]) for v in (3.0, 3.99, 4.0, 5.5, 7.0, 9.0, 9.5)] == [
        "3 to 4", "3 to 4", "4 to 5.5", "5.5 to 7", "7 to 9", "7 to 9", None]
    assert [W.turns_band(t, 20, 40) for t in (None, 19.9, 20.0, 40.0, 40.1)] == [None, None, "20 to 40", "20 to 40", "more than 40"]
    sets = round4_config()["sets"]
    f = W.family_columns(sets["N1"], {"given": {"mu_in": 1e-4, "mu_out": 2e-4, "c": 0.5}})
    assert f == {"mu_in": 1e-4, "mu_out": 2e-4, "c": 0.5, "c_band": "above 0.45"}
    f = W.family_columns(sets["N2"], {"given": {"m_in": 0.01, "m_out": 0.02, "eps_in": -0.45}, "close_pair": "13",
                                      "hierarchy": {"hierarchical": False, "h_min_outer_over_inner": 0.6, "near_threshold": False,
                                                    "light_pair_turns_in_rotating_frame": 0, "n_samples": 4096}})
    assert f == {"m_in": 0.01, "m_out": 0.02, "eps_in": -0.45, "eps_sign": "negative", "abs_eps_band": "from 0.40", "closest_pair": "13",
                 "hierarchical": 0, "h_min_outer_over_inner": 0.6, "near_threshold": 0, "light_pair_turns_in_rotating_frame": 0}
    assert list(f) == RUN.family_column_names(sets["N2"])
    f = W.family_columns(sets["N3"], {"given": {"resonance": "3:2", "m_in": 0.002, "m_out": 0.003, "eps_in": 0.1, "sign_out": -1, "side": 1}})
    assert f == {"resonance": "3:2", "m_in": 0.002, "m_out": 0.003, "eps_in": 0.1, "sign_out": -1, "side": 1}
    f = W.family_columns(sets["K"], {"given": {"beta": 0.1, "q_m3_over_m2": 0.5, "eccentricity": 0.3}})
    assert f == {"beta": 0.1, "q": 0.5, "e": 0.3, "beta_band": "0.08 to 0.12"}
    f = W.family_columns(sets["U4"], {"given": {"q_in_m3_over_m2": 0.4, "q_out_m1_over_pair": 0.3, "X_nominal_period_ratio": 6.0}})
    assert f == {"q_in": 0.4, "q_out": 0.3, "X": 6.0, "X_band": "5.5 to 7"}
    for s in sets:
        assert RUN.family_column_names(sets[s])[:len(sets[s]["labels"]["columns"])] == sets[s]["labels"]["columns"]


# ---------------------------------------------------------------------------------------------
# rho_50, the rung plan, the cost rule
# ---------------------------------------------------------------------------------------------
def test_rho50_is_the_frozen_radius_with_the_round3_codes():
    rhos = [0.01, 0.0178, 0.0316, 0.0562]
    assert T.rho50_coded(rhos, [1.0, 0.75, 0.25, 0.0]) == pytest.approx((0.0178 * (0.0316 / 0.0178) ** 0.5, 0))
    assert T.rho50_coded(rhos, [0.4, 1.0, 1.0, 0.0]) == (0.01 / 3.0, -1)
    assert T.rho50_coded(rhos, [1.0, 0.9, 0.6, 0.5]) == (0.0562 * 3.0, 1)
    assert T.rho50_coded(rhos, [1.0, 0.5, 0.4, 0.9])[0] == pytest.approx(0.0178)       # a share of exactly 1/2 at the lower rung
    # the lowest downward crossing counts, whatever comes above it
    assert T.rho50_coded(rhos, [0.75, 0.25, 0.75, 0.25])[0] == pytest.approx(0.01 * 1.78 ** 0.5)
    assert T.crossing_pair([1.0, 0.75, 0.25, 0.0]) == 1 and T.crossing_pair([0.4, 1, 1, 0]) is None and T.crossing_pair([1, 1, 1]) is None


def test_the_rung_plan_of_lock_section_7():
    quarter = [round(10 ** (-j / 4), 10) for j in range(24, 0, -1)]            # 1e-6 ... 0.562, quarter decades
    i = quarter.index(round(10 ** (-8 / 4), 10))                              # the rung 0.01
    r50 = 0.012
    rungs = T.plan_rungs(quarter, r50, i)
    # within -0.75 to +0.5 decades: 0.00316 (-0.58), 0.00562, 0.01, 0.0178, 0.0316 (+0.42); five rungs, all taken
    assert [round(quarter[j], 6) for j in rungs] == [0.003162, 0.005623, 0.01, 0.017783, 0.031623]
    # a dense ladder: more than six in the window, the six nearest are kept, and the crossing pair is among them
    dense = [0.001 * 10 ** (j / 8) for j in range(25)]
    r50 = dense[10] * 1.01
    rungs = T.plan_rungs(dense, r50, 10)
    assert len(rungs) == 6 and 10 in rungs and 11 in rungs and rungs == sorted(rungs) and rungs == [8, 9, 10, 11, 12, 13]
    # a tie in distance: the lower rung is kept
    lad = [1.0, 2.0, 4.0, 8.0, 16.0, 32.0, 64.0, 128.0]
    rungs = T.plan_rungs(lad, 8.0, 3, below=10, above=10, max_n=2)
    assert rungs == [2, 3, 4]              # 8 itself, then 4 (tie with 16: the lower), and the crossing pair (3, 4) always
    # a coarse ladder: the upper rung of the crossing pair lies outside the window and is taken all the same
    coarse = [1e-5, 1e-4, 1e-3, 1e-2, 1e-1]
    rungs = T.plan_rungs(coarse, 1.05e-3, 2)
    assert rungs == [2, 3]
    # the ends of the window are included
    assert T.plan_rungs([10 ** -0.75, 1.0, 10 ** 0.5, 10.0], 1.0, 1) == [0, 1, 2]


def _cost_cfg():
    return round4_config()


def test_the_second_decision_point_of_the_cost_rule():
    cfg = _cost_cfg()
    plan = RL.effective_plan(_with_cuts(0))
    main = {"N1": 50 * 3600.0, "N2": 30 * 3600.0, "N3": 30 * 3600.0, "K": 3 * 3600.0, "U4": 6.5 * 3600.0}
    plans = {"N1": [(r, 360.0) for r in range(8)], "N2": [(r, 180.0) for r in range(24)], "N3": [(r, 180.0) for r in range(24)]}
    res = RUN.cost_after_main(cfg, plan, main, plans)
    t = res["terms"]
    assert t["main_N1"] == 50 and t["recheck"] == pytest.approx(0.13 * 119.5)
    assert t["long_N1"] == pytest.approx(8 * 360 * 4 * 1.3 / 3600) and t["long_N2"] == pytest.approx(24 * 180 * 16 * 1.3 / 3600)
    assert t["stage1_and_second_code"] == 5 and t["projection"] == pytest.approx(sum(v for k, v in t.items() if k != "projection"))
    assert res["cuts_applied_after_the_main_runs"] == [] and res["horizon_first_n"] == {"N1": 8, "N2": 24, "N3": 24}
    # LOGBOOK.md entry 28, decision 1: the ceiling is 240 CPU hours (it was 200); the made-up CPU hours below were
    # chosen for that ceiling
    ceiling = cfg["cost_rule"]["ceiling_cpu_hours"]
    assert ceiling == 240.0 and res["ceiling_cpu_hours"] == 240.0
    assert t["projection"] < ceiling
    # above the ceiling: cut 1, and if that is not enough cut 3; one at a time
    main2 = dict(main, N1=93 * 3600.0)
    res = RUN.cost_after_main(cfg, plan, main2, plans)
    assert res["steps"][0]["terms"]["projection"] > ceiling
    assert res["cuts_applied_after_the_main_runs"] == [1] and res["horizon_first_n"] == {"N1": 0, "N2": 24, "N3": 24}
    assert res["terms"]["long_N1"] == 0 and res["terms"]["projection"] <= ceiling
    # a projection between the earlier ceiling of 200 and the ceiling of 240 applies no cut
    res = RUN.cost_after_main(cfg, plan, dict(main, N1=57 * 3600.0), plans)
    assert 200 < res["terms"]["projection"] < ceiling and res["cuts_applied_after_the_main_runs"] == []
    main3 = dict(main, N1=140 * 3600.0)
    res = RUN.cost_after_main(cfg, plan, main3, plans)
    assert res["cuts_applied_after_the_main_runs"] == [1, 3] and res["horizon_first_n"] == {"N1": 0, "N2": 16, "N3": 16}
    assert res["terms"]["long_N2"] == pytest.approx(16 * 180 * 16 * 1.3 / 3600) and len(res["steps"]) == 3
    # cut 3 keeps the earliest 16 by rank
    plans_r = {"N1": [], "N2": [(r, 100.0 if r < 16 else 10000.0) for r in range(24)], "N3": plans["N3"]}
    res = RUN.cost_after_main(cfg, plan, dict(main, N1=140 * 3600.0), plans_r)
    assert res["cuts_applied_after_the_main_runs"] == [1, 3] and res["terms"]["long_N2"] == pytest.approx(16 * 100 * 20.8 / 3600)
    assert res["projection_above_the_ceiling_after_every_cut_that_can_still_be_applied"] is True
    # a cut made before the freeze is not applied a second time, and its term is 0 from the start
    plan1 = RL.effective_plan(_with_cuts(1))
    res = RUN.cost_after_main(cfg, plan1, main3, plans)
    assert res["steps"][0]["terms"]["long_N1"] == 0 and res["cuts_applied_after_the_main_runs"] == [3]
    # the gate not met: every term of N1 is 0; cut 1 is still taken in its order and changes nothing
    plan_g = RL.effective_plan(_with_cuts(0, gate=False))
    res = RUN.cost_after_main(cfg, plan_g, dict(main, N1=0.0, N2=150 * 3600.0), plans)
    assert res["steps"][0]["terms"]["long_N1"] == 0 and res["cuts_applied_after_the_main_runs"][0] == 1
    assert res["steps"][1]["terms"]["projection"] == res["steps"][0]["terms"]["projection"]


# ---------------------------------------------------------------------------------------------
# tables from made-up neighbour records
# ---------------------------------------------------------------------------------------------
def fake_record(orbit, tag, j, rho, k, regular, energy=1e-13, alive=True, megno=None, status=None):
    """A made-up neighbour record with the fields that label v2 reads. regular: {horizon: True,
    False (chaotic), or None (the run ended before the horizon)}."""
    hz, lin = {}, {}
    ended = any(v is None for v in regular.values())
    for h, reg in regular.items():
        if reg is None:
            hz[str(h)] = {"alive": False}
        else:
            hz[str(h)] = {"alive": True, "megno": megno if megno is not None else (2.0 if reg else 9.0), "excursion": 0.01,
                          "energy_err": energy}
            if reg and energy <= 1e-9:
                lin[str(h)] = {"span": int(h), "excursion": 0.01}
    return {"id": f"{orbit}|{tag}|r{j}|k{k}", "orbit": orbit, "rho": rho, "rho_index": j, "k": k,
            "status": status or ("escape" if ended else "completed"), "energy_err": energy, "horizons": hz, "linear": lin,
            "level_shift": 0.001 * (j + 1), "tol": 1e-18, "cpu_total": 0.5}


def write_main_runs(out, shares_by_orbit, ladder=LADDER, drop=None, recheck_flip=()):
    """Main records with the given share of regular neighbours per rung (multiples of 1/32)."""
    recs, rechk = [], []
    for orbit, shares in shares_by_orbit.items():
        for j, s in enumerate(shares):
            n_reg = round(s * 32)
            for k in range(32):
                if drop and (orbit, j, k) in drop:
                    continue
                reg = k < n_reg
                recs.append(fake_record(orbit, "iso", j, ladder[j], k, {1000: True if j < 3 else reg, 2000: reg}))
                if k % 8 == 0:
                    flip = (orbit, j, k) in recheck_flip
                    rechk.append(fake_record(orbit, "tol", j, ladder[j], k, {1000: reg, 2000: (not reg) if flip else reg}))
    (out / "neighbours.jsonl").write_text("".join(json.dumps(r) + "\n" for r in recs))
    (out / "recheck_tol.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rechk))


SHARES = {"dev-a": [1, 1, 1, 0.75, 0.25, 0, 0, 0, 0, 0],                 # inside the ladder
          "dev-b": [0.25, 1, 1, 1, 0, 0, 0, 0, 0, 0.5],                 # below the lowest rung; a tail; a share of 1/2 again
          "dev-c": [1, 1, 1, 1, 1, 1, 1, 1, 1, 0.75]}                   # never falls through 1/2


def test_the_orbit_table_from_made_up_records(tmp_path):
    cfg = rehearsal_config()
    out = tmp_path / "Xdev"
    made_up_folder(out)
    write_main_runs(out, SHARES, recheck_flip={("dev-a", 3, 8), ("dev-a", 4, 0)})
    cols, rows, curves = T.orbit_table(out, cfg, "Xdev")
    assert cols[:6] == ["set", "orbit_id", "mu", "P_R", "P_V", "turns_band"]
    assert cols[6:10] == ["n_neighbours_expected", "n_neighbours_found", "n_linear_errors", "complete"]
    assert cols[10:14] == ["share_v2_final_r00", "share_v2_half_r00", "n_regular_v2_final_r00", "n_r00"]
    assert cols[-8:] == ["rho50_v2_final", "rho50_code_v2_final", "rho50_v2_half", "rho50_code_v2_half", "tail", "recrossing",
                         "n_recheck", "n_recheck_label_changed"]
    a, b, c = rows
    assert a["P_R"] == "0.01" and a["mu"] == "1", "the columns of predictions.csv are copied as text"
    assert (a["complete"], a["n_neighbours_found"], a["n_neighbours_expected"]) == (1, 320, 320)
    assert [a[f"share_v2_final_r{j:02d}"] for j in range(10)] == SHARES["dev-a"] and a["n_regular_v2_final_r03"] == 24 and a["n_r03"] == 32
    assert a["rho50_code_v2_final"] == 0 and a["rho50_v2_final"] == pytest.approx(0.00562 * (0.01 / 0.00562) ** 0.5)
    assert (a["tail"], a["recrossing"]) == (0, 0) and (a["n_recheck"], a["n_recheck_label_changed"]) == (40, 2)
    assert a["share_v2_half_r00"] == 1 and a["share_v2_half_r04"] == 0.25
    assert (b["rho50_code_v2_final"], b["rho50_v2_final"]) == (-1, LADDER[0] / 3.0) and (b["tail"], b["recrossing"]) == (1, 1)
    assert (c["rho50_code_v2_final"], c["rho50_v2_final"]) == (1, LADDER[-1] * 3.0) and (c["tail"], c["recrossing"]) == (1, 0)
    assert len(curves) == 3 * 2 * 10 and {x["which"] for x in curves} == {"final", "half"}
    row = next(x for x in curves if x["orbit_id"] == "dev-a" and x["which"] == "final" and x["rho_index"] == 3)
    assert (row["n"], row["n_regular_v2"], row["n_chaotic"], row["share_v2"], row["horizon"], row["rho"]) == (32, 24, 8, 0.75, 2000, LADDER[3])
    text = RL.csv_text(T.CURVE_COLUMNS, curves)
    assert text.splitlines()[0] == ",".join(T.CURVE_COLUMNS)


def test_an_orbit_with_a_planned_neighbour_without_a_result_is_a_technical_failure(tmp_path):
    cfg = rehearsal_config()
    out = tmp_path / "Xdev"
    made_up_folder(out)
    write_main_runs(out, SHARES, drop={("dev-b", 2, 5)})
    # a record with the status "error" is no result either
    rows = RL.read_jsonl(out / "neighbours.jsonl")
    for r in rows:
        if r["id"] == "dev-c|iso|r0|k0":
            r.update(status="error", horizons={})
    (out / "neighbours.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    _, rows, curves = T.orbit_table(out, cfg, "Xdev")
    a, b, c = rows
    assert a["complete"] == 1 and b["complete"] == 0 and c["complete"] == 0
    assert b["n_neighbours_found"] == 319 and "rho50_v2_final" not in b and "share_v2_final_r00" not in b and "tail" not in b
    assert {x["orbit_id"] for x in curves} == {"dev-a"}
    text = RL.csv_text(*T.orbit_table(out, cfg, "Xdev")[:2])
    line_b = text.splitlines()[2].split(",")
    assert line_b[1] == "dev-b" and line_b[9] == "0" and set(line_b[10:]) == {""}


def test_the_horizon_plan_and_the_horizon_tables_from_made_up_records(tmp_path):
    cfg = rehearsal_config()
    out = tmp_path / "Xdev"
    made_up_folder(out, horizon=("dev-a", "dev-b", "dev-c"))
    write_main_runs(out, SHARES)
    plan_set = {"n_periods_long": 8000, "horizons": [2000, 4000, 8000]}
    plan = T.horizon_plan(out, cfg, "Xdev", plan_set)
    a, b, c = plan["orbits"]
    r50 = 0.00562 * (0.01 / 0.00562) ** 0.5
    assert a["planned"] and a["rho50_main"] == pytest.approx(r50) and a["crossing_pair"] == [3, 4]
    # window -0.75 to +0.5 decades of 0.0075: 0.00178 (-0.62) ... 0.0178 (+0.38); five rungs
    assert a["rungs"] == [1, 2, 3, 4, 5] and (a["lowest_planned_rho"], a["top_planned_rho"]) == (LADDER[1], LADDER[5])
    assert a["cpu_main_on_planned_rungs"] == pytest.approx(5 * 32 * 0.5)
    assert (b["planned"], b["code_main"], b["rungs"]) == (False, -1, []) and "censored below" in b["why_no_plan"]
    assert (c["planned"], c["code_main"]) == (False, 1) and "censored above" in c["why_no_plan"]
    RL.write_json(out / "horizon_plan.json", plan, cfg)
    # long runs of dev-a: at 2,000 as the main runs; by 8,000 the rung 3 loses 12 neighbours (share 0.375) and the rung 2 loses 4
    long, rechk = [], []
    for j in a["rungs"]:
        n2000 = round(SHARES["dev-a"][j] * 32)
        n8000 = {2: 28, 3: 12}.get(j, n2000)
        for k in range(32):
            reg = {2000: k < n2000, 4000: k < n2000, 8000: k < n8000}
            if (j, k) == (1, 31):
                rec = fake_record("dev-a", "long", j, LADDER[j], k, {2000: True, 4000: True, 8000: True}, energy=5e-9)   # misses the energy condition
                rec["horizons"]["2000"]["energy_err"] = 1e-13
                rec["linear"] = {"2000": {"span": 2000, "excursion": 0.01}}
            elif (j, k) == (1, 30):
                rec = fake_record("dev-a", "long", j, LADDER[j], k, {2000: True, 4000: None, 8000: None}, energy=3e-12)  # ended early
            else:
                rec = fake_record("dev-a", "long", j, LADDER[j], k, reg)
            long.append(rec)
            if k % 8 == 0:
                flip = (j, k) == (2, 0)
                rechk.append(fake_record("dev-a", "longtol", j, LADDER[j], k, {2000: reg[2000], 4000: reg[4000],
                                                                             8000: (not reg[8000]) if flip else reg[8000]}))
    (out / "neighbours_long.jsonl").write_text("".join(json.dumps(r) + "\n" for r in long))
    (out / "recheck_long.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rechk))
    tcols, trows, ncols, nrows, curves = T.horizon_tables(out, cfg, "Xdev", first_n=3)
    assert tcols[:12] == ["set", "orbit_id", "rank", "planned", "n_long_expected", "n_long_found", "complete_long", "labels_2000_compared",
                          "labels_2000_differ", "lowest_planned_rho", "top_planned_rho", "n_rungs"]
    assert tcols[12:18] == ["rho50_2000", "rho50_code_2000", "rho50_4000", "rho50_code_4000", "rho50_8000", "rho50_code_8000"]
    assert tcols[18:23] == ["rho50_main", "code_main", "turns_band", "P_R", "P_V"]
    assert tcols[23:] == ["label_words_2000_differ", "scored", "left_planned_rungs", "change_or_bound_dex"]
    ra, rb, rc = trows
    assert (ra["planned"], ra["n_long_expected"], ra["n_long_found"], ra["complete_long"], ra["n_rungs"]) == (1, 160, 160, 1, 5)
    assert (ra["labels_2000_compared"], ra["labels_2000_differ"]) == (160, 0)
    assert ra["rho50_2000"] == pytest.approx(r50) and ra["rho50_code_2000"] == 0, "at 2,000 periods the planned rungs give the main radius"
    assert ra["rho50_4000"] == pytest.approx(r50)
    # at 8,000: shares 1 (30/32 at rung 1: one ended early, one misses the energy), 28/32, 12/32: the crossing moved down to (2, 3)
    t = (28 / 32 - 0.5) / (28 / 32 - 12 / 32)
    assert ra["rho50_code_8000"] == 0 and ra["rho50_8000"] == pytest.approx(LADDER[2] * (LADDER[3] / LADDER[2]) ** t)
    assert (ra["scored"], ra["left_planned_rungs"]) == (1, None)
    assert ra["change_or_bound_dex"] == pytest.approx(math.log10(ra["rho50_8000"] / r50)) and ra["change_or_bound_dex"] < 0
    assert (rb["scored"], rb.get("change_or_bound_dex")) == (0, None), "an orbit without a plan is planned and not scored"
    assert (rb["planned"], rb["n_long_expected"], rb["complete_long"], rb.get("rho50_8000")) == (0, 0, 0, None) and rb["code_main"] == -1
    assert rc["planned"] == 0 and rc["code_main"] == 1
    assert len(nrows) == 160 and ncols[:7] == ["set", "orbit_id", "rho_index", "rho", "k", "status", "regular_main_2000"]
    by = {(r["rho_index"], r["k"]): r for r in nrows}
    e = by[(1, 31)]
    assert (e["regular_2000"], e["regular_8000"], e["energy_err_final"], e["energy_miss_final"]) == (1, 0, 5e-9, 1)
    e = by[(1, 30)]
    assert (e["status"], e["regular_2000"], e["regular_4000"], e["regular_8000"], e["energy_err_final"], e["energy_miss_final"]) == (
        "escape", 1, 0, 0, 3e-12, 0), "a run that ended before the final horizon carries its own energy error"
    assert (by[(2, 0)]["rechecked"], by[(2, 0)]["regular_8000"], by[(2, 0)]["regular_final_recheck"]) == (1, 1, 0)
    assert (by[(2, 8)]["rechecked"], by[(2, 8)]["regular_final_recheck"]) == (1, 1) and by[(2, 1)]["rechecked"] == 0
    assert sum(r["regular_main_2000"] for r in nrows) == sum(r["regular_2000"] for r in nrows)
    assert len(curves) == 5 * 3 and {c_["which"] for c_ in curves} == {"long"}
    # the horizon list in force after cut 3 of the second decision point: the plan rows with rank below first_n
    assert [r["orbit_id"] for r in T.horizon_tables(out, cfg, "Xdev", first_n=1)[1]] == ["dev-a"]
    # a radius that leaves its planned rungs is coded on the planned rungs: below the lowest planned rung
    for r in long:
        if r["rho_index"] == 1:
            r["horizons"]["8000"] = {"alive": True, "megno": 9.0, "excursion": 0.01, "energy_err": 1e-13}
    (out / "neighbours_long.jsonl").write_text("".join(json.dumps(r) + "\n" for r in long))
    ra = T.horizon_tables(out, cfg, "Xdev", first_n=3)[1][0]
    assert (ra["rho50_code_8000"], ra["rho50_8000"]) == (-1, LADDER[1] / 3.0) and ra["rho50_code_2000"] == 0
    assert ra["lowest_planned_rho"] == LADDER[1], "the bound of LOGBOOK.md entry 27, decision 4, is formed from this column"
    assert (ra["scored"], ra["left_planned_rungs"]) == (1, "below"), "an orbit that leaves its planned rungs is a scored orbit"
    assert ra["change_or_bound_dex"] == pytest.approx(math.log10(LADDER[1] / r50)), "it is kept with its bound"
    # below at one horizon read and above at another: below decides; above alone gives the bound above
    made = {"rho50_2000": 0.01, "rho50_code_2000": 0, "rho50_code_8000": 1, "rho50_code_32000": -1, "rho50_32000": 0.001,
            "lowest_planned_rho": 0.004, "top_planned_rho": 0.03}
    assert T.bound_of(made, [8000, 32000], 32000) == {"left_planned_rungs": "below", "change_or_bound_dex": pytest.approx(math.log10(0.4))}
    made.update(rho50_code_32000=0, rho50_32000=0.02)
    assert T.bound_of(made, [8000, 32000], 32000) == {"left_planned_rungs": "above", "change_or_bound_dex": pytest.approx(math.log10(3.0))}
    made.update(rho50_code_8000=0)
    assert T.bound_of(made, [8000, 32000], 32000) == {"left_planned_rungs": None, "change_or_bound_dex": pytest.approx(math.log10(2.0))}
    # a long run that is missing: the orbit is not complete and gets no radius
    (out / "neighbours_long.jsonl").write_text("".join(json.dumps(r) + "\n" for r in long[:-1]))
    tc, tr, nc, nr, cu = T.horizon_tables(out, cfg, "Xdev", first_n=3)
    assert (tr[0]["complete_long"], tr[0]["n_long_found"], tr[0].get("rho50_8000"), tr[0]["scored"]) == (0, 159, None, 0)
    assert [r["status"] for r in nr].count("missing") == 1 and not cu
    # a label at 2,000 periods that differs from the main run (condition d)
    long[0]["horizons"]["2000"]["megno"] = 9.0
    (out / "neighbours_long.jsonl").write_text("".join(json.dumps(r) + "\n" for r in long))
    assert T.horizon_tables(out, cfg, "Xdev", first_n=3)[1][0]["labels_2000_differ"] == 1


# ---------------------------------------------------------------------------------------------
# the join with the second code, on made-up tables
# ---------------------------------------------------------------------------------------------
def _second_folder(tmp_path, second_rows):
    out = tmp_path / "Kdev"
    out.mkdir()
    cfg = rehearsal_config()
    plan = RL.effective_plan(cfg)
    ent = lambda i, n, role, rank=None: {"id": i, "selected": True, "selection_index": n, "group": "in_scope" if role == "deciding" else role,  # noqa: E731
                                         "role": role, "horizon_rank": rank}
    sel = {"effective_plan": plan, "entries": [ent("u", 0, "linearly_unstable"), ent("a", 1, "deciding"), ent("b", 2, "deciding"),
                                               ent("c", 3, "deciding"), {"id": "z", "selected": False}]}
    RL.write_json(out / "selection.json", sel)
    pred = [{"id": "u", "status": "ok", "prediction_kind": "not_regular", "P_R": 0.0, "P_V": 0.0, "mu": 1.6, "cpu_predict": 1.0},
            {"id": "a", "status": "ok", "prediction_kind": "radius", "P_R": 0.01, "P_V": 0.02, "mu": 1.0, "library_sha256": "x", "cpu_library": 3.0},
            {"id": "b", "status": "ok", "prediction_kind": "radius", "P_R": 0.01, "P_V": 0.02, "mu": 1.0},
            {"id": "c", "status": "ok", "prediction_kind": "abstain", "abstain_reason": "K and m: no agreed value", "P_R": None, "P_V": None, "mu": 1.0}]
    (out / "predict.jsonl").write_text("".join(json.dumps(r) + "\n" for r in pred))
    (out / "second_input.jsonl").write_text("".join(json.dumps({"id": i}) + "\n" for i in ("a", "b", "c")))
    (out / "second_code.csv").write_text(RL.csv_text(["id", "status", "case", "P_R_s1", "P_V_s1", "rho_geo_s1", "rho_res_s1", "E_perp_s1"], second_rows))
    (out / "second_code.log").write_text("# sha256(r4second.py) = " + "5" * 64 + "\n# version(r4second.py) = r4second made-up\n")
    return {"cfg": cfg, "sc": cfg["sets"]["Kdev"], "out": out, "name": "Kdev"}


def test_the_columns_of_the_second_code_in_predictions_csv(tmp_path):
    ctx = _second_folder(tmp_path, [
        {"id": "a", "status": "radius", "P_R_s1": 0.01 * (1 + 2e-6), "P_V_s1": 0.02 * (1 - 5e-6), "rho_geo_s1": 0.03, "rho_res_s1": 0.04, "E_perp_s1": 70.0},
        {"id": "b", "status": "radius", "P_R_s1": 0.01 * (1 + 3e-4), "P_V_s1": 0.02},
        {"id": "c", "status": "radius", "P_R_s1": 0.011, "P_V_s1": 0.021}])
    cols, rows = RUN.prediction_rows(ctx)
    for block in (RUN.COL_IDENTITY, RUN.COL_CLOSURE, RUN.COL_SCOPE, RUN.COL_RECORD, RUN.COL_INPUTS, RUN.COL_LIBRARY, RUN.COL_CLOUD2,
                  RUN.COL_SECOND, RUN.COL_FLAGS):
        i = cols.index(block[0])
        assert cols[i:i + len(block)] == block
    assert not any(c.startswith("cpu_") or c in ("id", "status", "error") for c in cols)
    u, a, b, c = rows
    assert (u["second_status"], u["P_R_second"], u["P_V_second"], u["rho_geo_second"], u["deciding"]) == ("not_asked", 0.0, 0.0, 0.0, 0)
    assert a["second_rel_diff"] == pytest.approx(5e-6) and (a["second_beyond_T_text"], a["second_only_one_code"]) == (0, 0)
    assert (a["second_version"], a["second_sha256"], a["E_perp_second"], a["deciding"], a["selection_index"]) == ("r4second made-up", "5" * 64, 70.0, 1, 1)
    assert b["second_rel_diff"] == pytest.approx(3e-4) and b["second_beyond_T_text"] == 1
    assert (c["second_only_one_code"], c.get("second_rel_diff"), c["P_R_second"]) == (1, None, 0.011)
    # a second-code prediction that is missing for a selected linearly stable orbit: refused
    (ctx["out"] / "second_code.csv").write_text("id,status\na,radius\nb,radius\n")
    assert "a second-code prediction is missing" in refused(RUN.prediction_rows, ctx)


# ---------------------------------------------------------------------------------------------
# the selection file from made-up rows
# ---------------------------------------------------------------------------------------------
def test_the_selection_counts_from_made_up_rows():
    cfg = _ready_test_config()
    plan = RL.effective_plan(cfg)
    plan["sets"]["N1"]["quota"] = {"deciding": 3, "linearly_unstable": 1}
    plan["sets"]["N1"]["horizon_first_n"] = 2
    ok = {"status": "ok", "refine": {"meets_bound": True}, "label": {"verdict": "stable"},
          "orb": {"masses": [1, 1, 1], "state0": [0] * 12, "period": 1.0, "relative_rotation": 0.0, "ell": 1.0, "u": 1.0},
          "twist": {"status": "ok", "omega": [0.1, 0.2], "sigma": [1, 1], "tau": [[1, 0], [0, 1]], "action_unit": 1.0}}
    ins = {"status": "ok", "in_scope": 1, "linearly_stable": 1, "prediction_kind": "radius", "km_agree": 1, "twist_status": "ok",
           "K": 1, "m_1": 0, "m_2": 0, "mu": 1.0}
    cands, prep, pred = [], {}, {}

    def add(i, cs, p=None, q=None, c=0.2, period=300.0):
        cands.append({"id": i, "draw_index": len(cands), "closure_state": cs, "c": c, "period": period})
        if p is not None:
            prep[i] = dict(p, id=i)
        if q is not None:
            pred[i] = dict(q, id=i)

    add("t0", "not_built", c=0.2, period=None)
    add("t1", "not_closed", c=0.2, period=200.0)
    add("t2", "closed_as_generated", ok, ins)
    add("t3", "closed_by_preparation", dict(ok, refine={"meets_bound": False}), c=0.5, period=500.0)      # missed the bound in stage 1
    add("t4", "closed_as_generated", ok, {"status": "error", "error": "the library raised"})               # prediction failed
    add("t5", "closed_as_generated", dict(ok, label={"verdict": "unstable"}), {"status": "error"})          # failed, linearly unstable
    add("t6", "closed_as_generated", dict(ok, label={"verdict": "unstable"}),
        {"status": "ok", "in_scope": 0, "out_of_scope_only_turns": 0, "linearly_stable": 0, "prediction_kind": "not_regular", "mu": 1.5})
    add("t7", "closed_as_generated", ok, dict(ins, in_scope=0, out_of_scope_only_turns=1))
    add("t8", "closed_as_generated", ok, dict(ins, km_agree=0, K=None, m_1=None, m_2=None, prediction_kind="abstain",
                                             abstain_reason="K and m: no agreed value"))
    add("t9", "closed_as_generated", ok, ins)
    add("t10", "not_closed", c=0.4, period=460.0)
    add("t11", "closed_as_generated", ok, ins)
    ctx = {"cfg": cfg, "sc": cfg["sets"]["N1"], "name": "N1", "plan": plan,
           "ladder": {"rho_ladder": LADDER, "source": "pilot_ladder_file", "file": "x", "sha256": "f" * 64}}
    roles = [RUN.role_of(RUN.group_of(c, prep.get(c["id"]), pred.get(c["id"])), "N1", None) for c in cands]
    n_stop, _ = RUN.walk_stop(roles, plan["sets"]["N1"]["quota"], plan["sets"]["N1"]["search_limits"])
    assert n_stop == 10
    sel, second = RUN.assemble_selection(ctx, cands, n_stop, prep, pred, [{"pool": 12, "stop_found": True}], 2, {"file": "x"}, False)
    assert "what_this_is" not in sel and sel["plays"] == "N1" and sel["n_walked"] == 10 and sel["n_candidates"] == 12
    assert sel["candidates_computed_beyond_the_stop_because_of_the_pool_size"] == 2
    assert [e["group"] for e in sel["entries"]] == ["not_built", "not_closed", "in_scope", "not_closed", "predict_failed", "predict_failed",
                                                    "linearly_unstable", "short_horizon", "in_scope", "in_scope"]
    assert [e["id"] for e in sel["entries"] if e["selected"]] == ["t2", "t6", "t8", "t9"]
    assert [e["selection_index"] for e in sel["entries"] if e["selected"]] == [0, 1, 2, 3]
    assert sel["selected_by_role"] == {"deciding": 3, "linearly_unstable": 1} and sel["complete"] is True and sel["exhausted"] is False
    assert sel["horizon_list"] == ["t2", "t8"] and [e["horizon_rank"] for e in sel["entries"] if e["selected"]] == [0, None, 1, None]
    s = sel["for_the_sentences"]
    assert s["linearly_stable_candidates_examined"] == 4 and s["of_them_out_of_scope"] == 1
    assert s["predict_failed_not_linearly_unstable"] == 1, "a failed prediction counts in the 5 % rule unless labeller A found the orbit linearly unstable"
    assert s["served_records_that_missed_the_closure_bound_in_stage_1"] == 1 and sel["served_records_that_missed_the_closure_bound_in_stage_1"] == ["t3"]
    assert s["built_candidates_not_closed"] == 2 and s["built_candidates_not_closed_in_the_whole_list"] == 2
    assert s["not_closed_by_band_of_c"] == [1, 0, 1] and s["not_closed_by_period"] == [1, 0, 1]
    assert s["not_closed_by_band_of_c_in_the_whole_list"] == [1, 1, 0] and s["not_closed_by_period_in_the_whole_list"] == [1, 0, 1]
    assert sel["counted_not_measured"]["K_and_m_disagree_among_the_walked"] == 1
    assert sel["effective_plan"]["sets"]["N1"]["quota"]["deciding"] == 3 and sel["ladder"]["rho_ladder"] == LADDER
    # the second code is asked for the selected linearly stable orbits with a twist; K and m are null where the calculations disagree
    assert [r["id"] for r in second] == ["t2", "t8", "t9"]
    assert (second[1]["K"], second[1]["m"]) == (None, None) and (second[0]["K"], second[0]["m"]) == (1, [0, 0])
    assert set(second[0]) == {"id", "orb", "twist", "K", "m"} and set(second[0]["twist"]) == set(RL.TWIST_INPUT_KEYS)
    assert set(second[0]["orb"]) == {"masses", "state0", "period", "relative_rotation", "ell", "u"}
    # the same rows give the same text: the file is a function of the stored rows
    again, _ = RUN.assemble_selection(ctx, cands, n_stop, prep, pred, [{"pool": 12, "stop_found": True}], 2, {"file": "x"}, False)
    assert RL.json_text(again) == RL.json_text(sel)


# ---------------------------------------------------------------------------------------------
# development orbits: a miniature rehearsal on the round-3 test set L, in a temporary folder
# ---------------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def mini(tmp_path_factory):
    """Stage 1, the anchor, the neighbour stage (stored records reused), the re-check and the
    tables for a stand-in of 3 orbits of the round-3 test set L (2 in scope, 1 linearly unstable),
    under a temporary root."""
    if not (R3 / "L" / "neighbours.jsonl").exists():
        pytest.skip("the round-3 test record (development data) is not in this copy")
    tmp = tmp_path_factory.mktemp("r4mini")
    root = tmp / "rehearsal_dev"
    cfg = rehearsal_config()
    cfg["out_root"] = str(root)
    cfg["order_of_sets"] = ["Kdev"]
    cfg["sets"] = {"Kdev": cfg["sets"]["Kdev"]}
    cfg["sets"]["Kdev"]["list"]["file"] = str(root / "_lists" / "Kdev_records.json")
    cfg["sets"]["Kdev"]["quota"] = {"deciding": 2, "linearly_unstable": 1}
    cfg["sets"]["Kdev"]["search_limits"] = {"linearly_unstable": 4}
    cfg["pool_initial"], cfg["pool_step"] = 9, 3
    f = tmp / "config_mini.json"
    f.write_text(json.dumps(cfg, indent=1) + "\n")
    mp = pytest.MonkeyPatch()
    mp.setattr(RL, "REHEARSAL_ROOT", root)
    out = root / "Kdev"
    log = {}

    def run(stage, *more, per_set=True):
        args = ["--config", str(f), "--stage", stage, "--workers", "3"] + (["--set", "Kdev"] if per_set else []) + list(more)
        return RUN.main(args)

    assert run("standins") == 0
    assert run("predict") == 0
    log["no_seal_yet"] = refused(run, "neighbours", "--anchor", "0" * 64)
    assert run("second_code") == 0
    log["seal_before_second"] = None
    assert run("seal") == 0
    log["no_anchor_yet"] = refused(run, "neighbours", "--anchor", "0" * 64)
    assert run("anchor", per_set=False) == 0
    anchor = RL.sha256(root / "seals_anchor.json")
    log["wrong_anchor"] = refused(run, "neighbours", "--anchor", "1" * 64)
    log["no_anchor_given"] = refused(run, "neighbours")
    log["tables_before_runs"] = refused(run, "tables", "--anchor", anchor)
    assert run("neighbours", "--anchor", anchor) == 0
    log["recheck_ok"] = run("recheck", "--anchor", anchor)
    assert run("tables", "--anchor", anchor) == 0
    yield {"tmp": tmp, "root": root, "out": out, "cfg_file": f, "cfg": cfg, "run": run, "anchor": anchor, "log": log}
    mp.undo()


@needs_round3_record
def test_mini_stage_1_writes_the_files_of_the_interface(mini):
    out = mini["out"]
    for f in ("labels.jsonl", "prep.jsonl", "predict.jsonl", "selection.json", "second_input.jsonl", "second_code.csv", "second_code.log",
              "predictions.csv", "predictions.sha256", "config_used.json", "stage_starts.jsonl", "stages.jsonl"):
        assert (out / f).exists(), f
    sel = RL.read_json(out / "selection.json")
    assert sel["what_this_is"] == RL.REHEARSAL_WORDS and sel["plays"] == "K" and sel["selected_by_role"] == {"linearly_unstable": 1, "deciding": 2}
    assert sel["n_walked"] == 9 and sel["complete"] and sel["quota"] == {"deciding": 2, "linearly_unstable": 1}
    for key in ("status", "set", "phase", "rule", "quota", "search_limits", "n_candidates", "n_walked", "pools",
                "candidates_computed_beyond_the_stop_because_of_the_pool_size", "n_selected", "walked_by_group", "quota_state", "complete",
                "exhausted", "counted_not_measured", "for_the_sentences", "entries", "plays", "selected_by_role", "effective_plan", "ladder",
                "list", "horizon_list"):
        assert key in sel, key
    for key in ("id", "draw_index", "closure_state", "group", "role", "selected", "hierarchical", "prep_status", "predict_status",
                "twist_status", "km_agree", "prediction_kind", "abstain_reason", "horizon_rank"):
        assert key in sel["entries"][0], key
    cols, rows = RL.read_csv_rows(out / "predictions.csv")
    want = RUN.COL_IDENTITY + RUN.COL_CLOSURE + RUN.COL_SCOPE + RUN.COL_RECORD + RUN.COL_INPUTS + RUN.COL_LIBRARY + RUN.COL_CLOUD2 \
        + RUN.COL_SECOND + RUN.COL_FLAGS + ["beta", "q", "e", "beta_band"]
    assert cols[:len(want)] == want
    assert [r["role"] for r in rows] == ["linearly_unstable", "deciding", "deciding"] and [r["selection_index"] for r in rows] == ["0", "1", "2"]
    u, a, b = rows
    assert (u["prediction_kind"], u["P_R"], u["P_V"], u["second_status"], u["P_R_second"], u["verdict"]) == ("not_regular", "0", "0", "not_asked", "0", "unstable")
    for r in (a, b):
        assert r["prediction_kind"] == "radius" and r["second_status"] == "radius" and r["verdict"] == "stable" and r["in_scope"] == "1"
        assert 0 < float(r["P_R"]) < 1 and 0 < float(r["P_V"]) < 1 and 0 < float(r["P_R_cloud2"]) < 1 and r["cloud2_missing"] == "0"
        assert abs(float(r["P_R_cloud2"]) / float(r["P_R"]) - 1) < 0.02, "the second cloud is another sample of the same radius"
        assert float(r["second_rel_diff"]) < 1e-4 and r["second_beyond_T_text"] == "0" and r["second_only_one_code"] == "0"
        assert r["library"].startswith("r4_rule") and len(r["library_sha256"]) == 64 and r["second_version"].startswith("r4second")
        assert r["km_agree"] == "1" and r["K"] == "1" and r["krein_signs"] in ("equal", "opposite") and r["turns_band"] in ("20 to 40", "more than 40")
        assert r["large_displacement_R"] in ("0", "1") and float(r["level_shift_rung_R"]) in mini["cfg"]["sets"]["Kdev"]["ladder"]["rho_ladder"]
    sec = RL.read_jsonl(out / "second_input.jsonl")
    assert [r["id"] for r in sec] == [a["orbit_id"], b["orbit_id"]]
    for f in ("stage_starts.jsonl", "stages.jsonl"):
        assert all("rehearsal" in r["what_this_is"] for r in RL.read_jsonl(out / f))
    stages = collections.Counter(r["stage"] for r in RL.read_jsonl(out / "stages.jsonl"))
    starts = collections.Counter(r["stage"] for r in RL.read_jsonl(out / "stage_starts.jsonl"))
    for st in ("predict", "second_code", "seal", "neighbours", "recheck", "tables"):
        assert stages[st] == 1, "one end line per stage that ended"
    assert starts["neighbours"] == 1, "a start that the anchor check refuses writes no line into the folder of the set"
    assert starts["tables"] == 2, "a start that is refused inside the stage leaves a start line and no end line"
    assert "rehearsal" in (out / "second_code.log").read_text().splitlines()[1]


@needs_round3_record
def test_mini_stage_2_is_refused_without_the_seal_file_and_without_the_anchor(mini):
    log = mini["log"]
    assert "predictions.sha256 does not exist" in log["no_seal_yet"] or "seals_anchor.json does not exist" in log["no_seal_yet"]
    assert "seals_anchor.json does not exist" in log["no_anchor_yet"]
    assert "does not have the SHA-256 given with --anchor" in log["wrong_anchor"]
    assert "needs --anchor" in log["no_anchor_given"]
    assert "is started only after the stages ['neighbours', 'recheck'] have ended" in log["tables_before_runs"]


@needs_round3_record
def test_mini_the_inputs_of_the_prediction_are_those_of_round_3(mini):
    """The stand-in orbits went through the frozen preparation again: mu, the stability angles,
    the twist, K and m, the scope flags and rho_S2 must be those that round 3 stored for them."""
    _, rows = RL.read_csv_rows(mini["out"] / "predictions.csv")
    _, old = RL.read_csv_rows(R3 / "L" / "predictions.csv")
    old = {r["orbit_id"]: r for r in old}
    n = 0
    for r in rows:
        o = old[r["orbit_id"]]
        for k in ("mu", "omega_1", "omega_2", "sigma_1", "sigma_2", "tau_11", "tau_12", "tau_22", "K", "m_1", "m_2", "km_agree", "in_scope",
                  "turns_min", "angle_distance_min", "verdict", "rho_S2", "kappa_exact"):
            if o[k] == "" and r[k] == "":
                continue
            n += 1
            if k == "verdict":
                assert r[k] == o[k]
            else:
                assert float(r[k]) == pytest.approx(float(o[k]), rel=1e-9, abs=1e-12), (r["orbit_id"], k)
    assert n >= 40


@needs_round3_record
def test_mini_a_second_start_of_stage_1_computes_nothing_and_replaces_nothing(mini):
    out, run = mini["out"], mini["run"]
    names = ("labels.jsonl", "prep.jsonl", "predict.jsonl", "selection.json", "second_input.jsonl", "second_code.csv", "second_code.log",
             "predictions.csv", "predictions.sha256")
    before = {f: ((out / f).read_bytes(), (out / f).stat().st_mtime_ns) for f in names}
    seal = RL.check_seal(out, "Kdev", mini["cfg"])["seal"]
    assert run("predict") == 0 and run("second_code") == 0 and run("seal") == 0
    assert run("anchor", per_set=False) == 0
    after = {f: ((out / f).read_bytes(), (out / f).stat().st_mtime_ns) for f in names}
    assert after == before, "no sealed file and no row file was written again"
    assert RL.check_seal(out, "Kdev", mini["cfg"])["seal"] == seal and RL.sha256(mini["root"] / "seals_anchor.json") == mini["anchor"]
    ends = [r for r in RL.read_jsonl(out / "stages.jsonl") if r["stage"] in ("predict", "second_code")]
    assert ends[-2]["info"]["sealed_before_this_start"] is True and ends[-1]["info"] == {"ran": False, "sealed": True, "seal": seal}


@needs_round3_record
def test_mini_a_sealed_folder_whose_rows_changed_is_refused_and_not_repaired(mini):
    out, run = mini["out"], mini["run"]
    text = (out / "predict.jsonl").read_text()
    sel_ids = [e["id"] for e in RL.selected_entries(out)]
    rows = [json.loads(ln) for ln in text.splitlines()]
    try:
        for r in rows:
            if r["id"] == sel_ids[1]:
                r["mu"] = r["mu"] * (1 + 1e-12)
        (out / "predict.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        assert "prediction_inputs_of_selected_orbits" in refused(run, "recheck", "--anchor", mini["anchor"])
        assert "differs" in refused(run, "seal") and "Sealed predictions are never replaced" in refused(run, "seal")
        # a row that would change the selection
        rows2 = [json.loads(ln) for ln in text.splitlines()]
        for r in rows2:
            if r["id"] == sel_ids[1]:
                r["in_scope"] = 0
        (out / "predict.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows2))
        msg = refused(run, "predict")
        assert "differs from the sealed files" in msg and "never computed again and never replaced" in msg
    finally:
        (out / "predict.jsonl").write_text(text)
    assert run("seal") == 0


@needs_round3_record
def test_mini_stored_records_stand_for_the_runs_and_the_tables_equal_those_of_round_3(mini):
    out = mini["out"]
    ends = {r["stage"]: r["info"] for r in RL.read_jsonl(out / "stages.jsonl")}
    assert ends["neighbours"]["jobs"] == 3 * 17 * 32 and ends["neighbours"]["reuse"]["reused"] == 3 * 17 * 32 and ends["neighbours"]["ran_now"] == 0
    assert ends["recheck"]["jobs"] == 3 * 17 * 4 and ends["recheck"]["reuse"]["reused"] == 3 * 17 * 4
    fc = RL.read_json(out / "fresh_check.json")
    assert fc["fresh_runs"] == 17 * 4 == fc["compared_with_a_stored_record"] == fc["equal_outside_the_timing_fields"], \
        "the worker of this pipeline gives the stored round-3 records outside the timing fields"
    recs = RL.read_jsonl(out / "neighbours.jsonl")
    assert all(r["reused_from"].startswith("results/110_round3_test/test_run/L/") for r in recs)
    assert {r["id"].split("|")[1] for r in recs} == {"iso"} and {r["id"].split("|")[1] for r in RL.read_jsonl(out / "recheck_tol.jsonl")} == {"tol"}
    chain = RL.read_jsonl(mini["root"] / "chain.jsonl")
    assert [(c["set"], c["stage"], c["file"]) for c in chain] == [("Kdev", "neighbours", "neighbours.jsonl"), ("Kdev", "recheck", "recheck_tol.jsonl")]
    assert chain[0]["sha256"] == RL.sha256(out / "neighbours.jsonl") and chain[0]["n_records"] == len(recs)
    cols, rows = RL.read_csv_rows(out / "orbit_table.csv")
    pcols, prows = RL.read_csv_rows(out / "predictions.csv")
    assert cols[:len(pcols)] == pcols and [{k: r[k] for k in pcols} for r in rows] == prows
    _, old = RL.read_csv_rows(R3 / "L" / "orbit_table.csv")
    old = {r["orbit_id"]: r for r in old}
    n = 0
    for r in rows:
        assert r["complete"] == "1" and r["n_neighbours_found"] == "544"
        for k in ["rho50_v2_final", "rho50_code_v2_final", "rho50_v2_half", "rho50_code_v2_half"] + [
                f"share_v2_{w}_r{j:02d}" for w in ("final", "half") for j in range(17)]:
            assert float(r[k]) == float(old[r["orbit_id"]][k]), (r["orbit_id"], k)
            n += 1
    assert n == 3 * 38
    meta = RL.read_json(out / "tables_meta.json")
    assert meta["seal"] == RL.check_seal(out, "Kdev", mini["cfg"])["seal"] and meta["anchor_sha256"] == mini["anchor"]
    assert meta["sha256"]["orbit_table.csv"] == RL.sha256(out / "orbit_table.csv") and len(meta["seal_checksums"]) == 9
    ccols, _ = RL.read_csv_rows(out / "share_curves.csv")
    assert ccols == T.CURVE_COLUMNS
    tcols, trows = RL.read_csv_rows(out / "timing.csv")
    assert tcols == ["orbit_id", "measurement", "n_expected", "n", "cpu_integrate", "cpu_indicators", "cpu_linear", "cpu_total",
                     "wall_seconds", "linear_errors", "errors"] and {r["measurement"] for r in trows} == {"main", "recheck"}


def _stored_job(set_name, tag, pick):
    """A job built from stored round-3 rows of one selected orbit, and the stored record."""
    from rfi import neighbourhood as nb
    run = R3 / set_name
    sel = [e for e in RL.read_json(run / "selection.json")["entries"] if e["selected"] and e["group"] == "in_scope"][0]
    prep = next(r for r in RL.read_jsonl(run / "prep.jsonl") if r["id"] == sel["id"])
    mu = float(next(r for r in RL.read_jsonl(run / "predict.jsonl") if r["id"] == sel["id"])["mu"])
    used = RL.read_json(run / "config_used.json")
    ladder = used["config"]["sets"][set_name]["rho_ladder"]
    frozen = RL.frozen_config(rehearsal_config())
    cfg = RL.run_cfg_for(frozen, 2000, [1000, 2000])
    jobs = {j["id"]: j for j in nb.make_jobs(prep["orb"], ladder, 32, cfg, tag=tag)}
    stored = {}
    with open(run / "neighbours.jsonl") as fh:
        for line in fh:
            if line.startswith('{') and sel["id"] in line:
                r = json.loads(line)
                if r["orbit"] == sel["id"]:
                    stored[(r["rho_index"], r["k"])] = r
    out = []
    for j, k in pick:
        job = dict(jobs[f"{sel['id']}|{tag}|r{j}|k{k}"], mu=mu)
        out.append((job, stored[(j, k)]))
    return out


@needs_round3_record
def test_the_long_worker_is_the_frozen_run_without_its_block_of_spectral_lines():
    """Two neighbours of a development orbit of set L, one that stays regular over 2,000 periods and
    one that does not: the copy of the frozen run function gives the stored record of the frozen
    worker in every field outside the run times and the fields of the block of spectral lines."""
    n_regular = 0
    for job, stored in _stored_job("L", "long", [(4, 0), (12, 3), (16, 5)]):
        rec = W.long_work(job)
        want = W.without_timing(W.without_spectra(stored))
        want["id"] = job["id"]
        got = W.without_timing(rec)
        assert got == want, job["id"]
        assert not any(k in b for b in rec["horizons"].values() for k in W.SPECTRAL_KEYS)
        n_regular += int(bool(rec["linear"]))
    assert n_regular >= 1, "at least one of the neighbours is regular, so that the linear excursion was compared as well"


@needs_round3_record
def test_the_neighbour_worker_is_the_frozen_worker():
    for job, stored in _stored_job("L", "iso", [(3, 1), (15, 2)]):
        job["manifest_sha256"] = None          # a key that the frozen worker must not see
        assert W.without_timing(W.neighbour_work(job)) == W.without_timing(stored)


@needs_round3_record
def test_K_is_handed_in_as_None_when_the_calculations_disagree_and_a_raised_error_is_recorded(mini, monkeypatch):
    import r3_predict as P3
    import r4_rule as R
    out, cfg = mini["out"], mini["cfg"]
    sel = RL.selected_entries(out)
    prep = {r["id"]: r for r in RL.read_jsonl(out / "prep.jsonl")}
    stored = {r["id"]: r for r in RL.read_jsonl(out / "predict.jsonl")}
    i = sel[1]["id"]
    item = {"id": i, "set": "Kdev", "prep": prep[i], "draw_index": 0, "n_periods": 2000, "mid": 1000, "scope": cfg["scope"],
            "sc": cfg["sets"]["Kdev"], "ladder": cfg["sets"]["Kdev"]["ladder"]["rho_ladder"],
            "level_shift": {"n_neighbours": 32, "base_seed": 20261224, "phase_mode": "uniform", "threshold": 0.05}, "turns_band_edge": 40}
    seen = {}
    real_predict, real_primitive = R.predict, P3.primitive

    def spy(orb, twist, K, m, *a, **k):
        seen["K"], seen["m"], seen["twist_keys"] = K, m, sorted(twist)
        return real_predict(orb, twist, K, m, *a, **k)

    def disagree(orb, omega):
        pr = real_primitive(orb, omega)
        pr.update(km_agree=0, K=None, m_1=None, m_2=None, K_B=pr["K_A"] + 1)
        return pr

    monkeypatch.setattr(R, "predict", spy)
    row = W.predict_work(dict(item))
    assert (seen["K"], seen["m"]) == (1, [0, 0]) and seen["twist_keys"] == sorted(RL.TWIST_INPUT_KEYS)
    same = [k for k in ("P_R", "P_V", "rho_geo", "rho_res", "E_perp", "P_R_cloud2", "P_V_cloud2", "mu", "K", "in_scope")]
    assert {k: row[k] for k in same} == {k: stored[i][k] for k in same}, "the same row from the same preparation row"
    monkeypatch.setattr(P3, "primitive", disagree)
    row = W.predict_work(dict(item))
    assert (seen["K"], seen["m"]) == (None, None)
    assert row["status"] == "ok" and row["prediction_kind"] == "abstain" and row["abstain_reason"] == "K and m: no agreed value"
    assert row["P_R"] is None and row["P_V"] is None and row["P_R_cloud2"] is None and row["K"] is None and row["km_agree"] == 0
    assert row["rho_S2"] is not None and row["in_scope"] == 1, "the orbit stays in scope and is counted as an abstention"
    assert RUN.group_of({"closure_state": "closed_as_generated"}, prep[i], row) == "in_scope"
    monkeypatch.setattr(P3, "primitive", real_primitive)

    def boom(*a, **k):
        raise FloatingPointError("made-up failure of the integrator")

    monkeypatch.setattr(R, "predict", boom)
    row = W.predict_work(dict(item))
    assert row["status"] == "error" and "made-up failure" in row["error"] and "P_R" not in row
    assert RUN.group_of({"closure_state": "closed_as_generated"}, prep[i], row) == "predict_failed"


# ---------------------------------------------------------------------------------------------
# a trial of the path of a test run, on development orbits, with a made-up manifest and logbook
# ---------------------------------------------------------------------------------------------
@needs_round3_record
def test_the_path_of_a_test_run_on_development_orbits_with_a_made_up_freeze(tmp_path, monkeypatch):
    """Phase 'test' with a made-up manifest, a made-up logbook and a made-up served list of 6
    candidates (4 development orbits of set L, one candidate "not built", one "not closed"). No
    round-4 list is opened: the function that serves the list is replaced. Shows, in the code path
    of r4_run.main: the freeze guard, the walk over candidates that are not built or not closed,
    the refusal of stage 2 until the seal and the checksum of the anchor stand in the logbook,
    fresh neighbour runs on a ladder of two rungs, the tables."""
    root = tmp_path / "test_run"
    monkeypatch.setattr(RL, "TEST_ROOT", root)
    monkeypatch.setattr(RL, "MANIFEST", tmp_path / "ROUND4_FREEZE_MANIFEST.txt")
    monkeypatch.setattr(RL, "LOGBOOK", tmp_path / "LOGBOOK.md")
    RL.LOGBOOK.write_text("made-up logbook\n")
    cfg = _ready_test_config()
    cfg["out_root"] = str(root)
    cfg["order_of_sets"] = ["K"]
    cfg["sets"] = {"K": cfg["sets"]["K"]}
    cfg["sets"]["K"]["quota"] = {"deciding": 1, "linearly_unstable": 1}
    cfg["sets"]["K"]["search_limits"] = {"linearly_unstable": 3}
    cfg["sets"]["K"]["ladder"]["rho_ladder"] = [1e-5, 1.78e-5]              # made-up ladder of two rungs
    f = tmp_path / "config_made_up_test.json"
    f.write_text(json.dumps(cfg, indent=1) + "\n")
    # the made-up manifest lists the config of this trial under its full path, and the guard is told that this file
    # is the one config of the test (in the campaign: experiments/137_round4_test/config_round4.json)
    monkeypatch.setattr(RL, "TEST_CONFIG", RL.rel(f))
    listed = (RL.RULE_LIBRARY, RL.SECOND_CODE, RL.RULE_TEXT, "experiments/137_round4_test/r4_lib.py", RL.TEST_CONFIG)
    monkeypatch.setattr(RL, "FREEZE_FILES", listed)
    RL.MANIFEST.write_text("".join(f"{RL.sha256(ROOT / f)}  {f}\n" for f in listed))
    msha = RL.sha256(RL.MANIFEST)
    src = R3 / "L"
    ids = [e["id"] for e in RL.read_json(src / "selection.json")["entries"] if e["selected"]][:3]      # unstable, unstable, in scope
    prep = {r["id"]: r for r in RL.read_jsonl(src / "prep.jsonl")}
    _, prows = RL.read_csv_rows(src / "predictions.csv")
    given = {r["orbit_id"]: {"beta": float(r["beta"]), "q_m3_over_m2": float(r["q"]), "eccentricity": float(r["e"])} for r in prows}

    def served(ctx):
        cands = [{"id": "made-up-0", "draw_index": 0, "closure_state": "not_built"},
                 {"id": "made-up-1", "draw_index": 1, "closure_state": "not_closed", "period": 6.0}]
        rows = {}
        for i in ids:
            cands.append({"id": i, "draw_index": len(cands), "closure_state": "closed_as_generated", "period": prep[i]["work"]["period"]})
            rows[i] = {"record": dict(prep[i]["work"], given=given[i]), "closed_by_preparation": False,
                       "closure_generated": prep[i]["refine"]["closure_used"]}
        return cands, rows, {"source": "made-up served list of development orbits"}

    monkeypatch.setattr(RUN, "served_list", served)

    def run(stage, *more, per_set=True):
        return RUN.main(["--config", str(f), "--stage", stage, "--workers", "3"] + (["--set", "K"] if per_set else []) + list(more))

    # guard 1
    assert "does not stand in LOGBOOK.md" in refused(run, "predict", "--manifest-sha256", msha)
    RL.LOGBOOK.write_text(f"made-up logbook\nfreeze: manifest {msha}\n")
    assert "no --manifest-sha256 was given" in refused(run, "predict")
    assert "does not have the SHA-256 given" in refused(run, "predict", "--manifest-sha256", "2" * 64)
    M = ["--manifest-sha256", msha]
    # (review, stages lens, major) another file of phase 'test' is refused although the freeze holds: here a copy with
    # another quota and another ceiling, which the manifest does not list
    other_cfg = json.loads(f.read_text())
    other_cfg["sets"]["K"]["quota"] = {"deciding": 5, "linearly_unstable": 1}
    other_cfg["cost_rule"]["ceiling_cpu_hours"] = 999.0
    other = tmp_path / "other_test_config_not_on_the_manifest.json"
    other.write_text(json.dumps(other_cfg, indent=1) + "\n")
    msg = refused(RUN.main, ["--config", str(other), "--stage", "predict", "--set", "K", "--workers", "3", *M])
    assert msg.startswith("REFUSED: the config in use is not the config that the manifest lists") and "Nothing was computed" in msg
    assert not root.exists(), "nothing was written for the other config"
    assert run("predict", *M) == 0
    out = root / "K"
    sel = RL.read_json(out / "selection.json")
    assert "what_this_is" not in sel and sel["phase"] == "test"
    assert RL.read_json(out / "config_used.json")["freeze"]["config"] == RL.TEST_CONFIG
    assert [e["group"] for e in sel["entries"]] == ["not_built", "not_closed", "linearly_unstable", "linearly_unstable", "in_scope"]
    assert sel["n_walked"] == 5 and sel["selected_by_role"] == {"linearly_unstable": 1, "deciding": 1}
    assert sel["for_the_sentences"]["built_candidates_not_closed"] == 1 and sel["counted_not_measured"]["not_built"] == 1
    assert {r["id"] for r in RL.read_jsonl(out / "prep.jsonl")} == set(ids), "nothing is computed for a candidate that is not built or not closed"
    assert run("second_code", *M) == 0 and run("seal", *M) == 0 and run("anchor", *M, per_set=False) == 0
    seal = RL.check_seal(out, "K", cfg, {"entries": RL.manifest_entries()[0]}, in_logbook=False)["seal"]
    anchor = RL.sha256(root / "seals_anchor.json")
    assert RL.read_json(root / "seals_anchor.json")["manifest_sha256"] == msha
    # stage 2: the anchor and the seal must stand in the logbook
    assert "needs --anchor" in refused(run, "neighbours", *M)
    msg = refused(run, "neighbours", *M, "--anchor", anchor)
    assert "SHA-256 of seals_anchor.json does not stand in LOGBOOK.md" in msg
    RL.LOGBOOK.write_text(RL.LOGBOOK.read_text() + f"anchor {anchor}\n")
    msg = refused(run, "neighbours", *M, "--anchor", anchor)
    assert "the seal of set K" in msg and "does not stand in LOGBOOK.md" in msg
    assert not (out / "neighbours.jsonl").exists()
    RL.LOGBOOK.write_text(RL.LOGBOOK.read_text() + f"seal of set K {seal}\n")
    assert run("neighbours", *M, "--anchor", anchor) == 0
    recs = RL.read_jsonl(out / "neighbours.jsonl")
    assert len(recs) == 2 * 2 * 32 and not any("reused_from" in r for r in recs) and all(r["status"] != "error" for r in recs)
    # the fresh runs are the stored round-3 runs of the same orbits on the same two rungs (same seeds)
    want = {}
    with open(src / "neighbours.jsonl") as fh:
        for line in fh:
            r = json.loads(line)
            if r["rho_index"] < 2 and r["orbit"] in ids:
                want[r["id"]] = r
    assert all(W.without_timing(r) == W.without_timing(want[r["id"]]) for r in recs)
    assert "is started only after" in refused(run, "tables", *M, "--anchor", anchor)
    assert run("recheck", *M, "--anchor", anchor) == 0 and run("tables", *M, "--anchor", anchor) == 0
    _, rows = RL.read_csv_rows(out / "orbit_table.csv")
    assert [r["complete"] for r in rows] == ["1", "1"] and "what_this_is" not in RL.read_json(out / "tables_meta.json")
    assert all("what_this_is" not in r for r in RL.read_jsonl(out / "stages.jsonl"))
    # a manifest that changes after the start: every stage refuses
    RL.MANIFEST.write_text(RL.MANIFEST.read_text() + "\n")
    assert "does not have the SHA-256 given" in refused(run, "tables", *M, "--anchor", anchor)
    # a rule file that no longer has the checksum of the manifest
    monkeypatch.setattr(RL, "FREEZE_FILES", listed[:3])
    RL.MANIFEST.write_text("".join(f"{'9' * 64 if f == RL.RULE_TEXT else RL.sha256(ROOT / f)}  {f}\n" for f in listed[:3]))
    assert "differ from the manifest" in refused(run, "tables", "--manifest-sha256", RL.sha256(RL.MANIFEST), "--anchor", anchor)


# ---------------------------------------------------------------------------------------------
# the repair after the three adversarial reviews of 27 December 2026 (README.md section 7)
# ---------------------------------------------------------------------------------------------
def test_a_test_run_refuses_every_config_but_the_one_that_the_manifest_lists(tmp_path, monkeypatch):
    """Review, stages lens, major. The freeze guard checked that the file config_round4.json on the
    manifest is unchanged and never that the file given with --config is that file. Quotas,
    ladders, cuts, the ceiling, the T3 bands and the gate are registered through the config."""
    exp = tmp_path / "experiments" / "137_round4_test"
    exp.mkdir(parents=True)
    cfg = _ready_test_config()
    real = exp / "config_round4.json"
    real.write_text(json.dumps(cfg, indent=1) + "\n")
    (tmp_path / "a.txt").write_text("a\n")
    monkeypatch.setattr(RL, "ROOT", tmp_path)
    monkeypatch.setattr(RL, "TEST_ROOT", tmp_path / "results" / "137_round4_test" / "test_run")
    monkeypatch.setattr(RL, "MANIFEST", tmp_path / "ROUND4_FREEZE_MANIFEST.txt")
    monkeypatch.setattr(RL, "LOGBOOK", tmp_path / "LOGBOOK.md")
    monkeypatch.setattr(RL, "FREEZE_FILES", ("a.txt", RL.TEST_CONFIG))
    assert RL.TEST_CONFIG == "experiments/137_round4_test/config_round4.json" and RL.TEST_CONFIG in RL.ROUND4_FILES

    def freeze(files):
        RL.MANIFEST.write_text("".join(f"{RL.sha256(tmp_path / f)}  {f}\n" for f in files))
        sha = RL.sha256(RL.MANIFEST)
        RL.LOGBOOK.write_text(f"made-up logbook\nmanifest {sha}\n")
        return sha

    M = freeze(("a.txt", RL.TEST_CONFIG))
    c, path, sha = RL.load_config(str(real))
    got = RL.check_freeze(c, M, path, sha)
    assert got["holds"] is True and got["config"] == RL.TEST_CONFIG
    # the reviewer's case: a second file of phase 'test' with another quota and another ceiling, not on the manifest
    other_cfg = copy.deepcopy(cfg)
    other_cfg["sets"]["K"]["quota"] = {"deciding": 5, "linearly_unstable": 1}
    other_cfg["cost_rule"]["ceiling_cpu_hours"] = 999.0
    other = exp / "other_test_config_not_on_the_manifest.json"
    other.write_text(json.dumps(other_cfg, indent=1) + "\n")
    c2, path2, sha2 = RL.load_config(str(other))
    assert RL.freeze_state(M)["holds"] is True and RL.effective_plan(c2)["sets"]["K"]["quota"] == {"deciding": 5, "linearly_unstable": 1}
    msg = refused(RL.check_freeze, c2, M, path2, sha2)
    assert msg.startswith("REFUSED: the config in use is not the config that the manifest lists")
    assert "other_test_config_not_on_the_manifest.json, not experiments/137_round4_test/config_round4.json" in msg and "Nothing was computed" in msg
    # the same file listed on the manifest as well: still refused, the manifest fixes the config by its path
    M2 = freeze(("a.txt", RL.TEST_CONFIG, "experiments/137_round4_test/other_test_config_not_on_the_manifest.json"))
    assert "is not the config that the manifest lists" in refused(RL.check_freeze, c2, M2, path2, sha2)
    assert RL.check_freeze(c, M2, path, sha)["holds"] is True
    # the content of the other config handed in under the path of the real one: the checksum decides
    assert "does not have the SHA-256 that the manifest lists" in refused(RL.check_freeze, c2, M2, path, sha2)
    # a caller that does not say which config it uses is refused (the first version of the guard took no path)
    assert "were not handed to the freeze guard" in refused(RL.check_freeze, c, M2)
    assert "were not handed to the freeze guard" in refused(RL.check_freeze, c, M2, path, None)


def test_the_manifest_holds_checksum_lines_only_and_names_the_notes_of_the_freeze(tmp_path, monkeypatch):
    """Review, blindness-and-sims lens, major. The lock asks that the manifest list every difference
    and every simulation change "with its reason". A reason line in the manifest makes every stage
    refuse; the reasons stand in ROUND4_FREEZE_NOTES.md, which the guard requires on the manifest."""
    assert RL.REQUIRED_AT_THE_FREEZE == ("PROTOCOL_ROUND4.md", "ROUND4_FREEZE_NOTES.md")
    assert set(RL.REQUIRED_AT_THE_FREEZE) <= set(RL.FREEZE_FILES) and RL.PROPOSED_LATER == ()
    for f in ("r4_stats.py", "r4_sentences.py", "r4_analyse.py", "r4_conclude.py", "r4_lib.py", "r4_workers.py", "r4_run.py", "r4_tables.py", "config_round4.json"):
        assert "experiments/137_round4_test/" + f in RL.FREEZE_FILES, f
    for f in ("experiments/134_round4_sims/s3_t3_band.py", "results/134_round4_sims/S3/s3_band.json", "results/134_round4_sims/S3/s3_samples.csv",
              "results/134_round4_sims/S3/s3_run_log.json"):
        assert f in RL.FREEZE_FILES and (ROOT / f).exists(), f
    assert len(set(RL.FREEZE_FILES)) == len(RL.FREEZE_FILES)
    sha = _made_up_freeze(tmp_path, monkeypatch)
    assert RL.freeze_state(sha)["holds"] is True
    lines = RL.MANIFEST.read_text()
    for extra in ("# ROUND 4 FREEZE MANIFEST\n", "change 1: T3 band 0.06 for N2 (simulation S3, s3_band.json)\n", "## reasons\n"):
        RL.MANIFEST.write_text(extra + lines if extra.startswith("#") else lines + extra)
        sha2 = RL.sha256(RL.MANIFEST)
        RL.LOGBOOK.write_text(f"manifest {sha2}\n")
        st = RL.freeze_state(sha2)
        why = " ".join(st["why"])
        assert st["holds"] is False and "the manifest holds checksum lines only" in why and "ROUND4_FREEZE_NOTES.md" in why, extra
        want, bad = RL.manifest_entries()
        assert len(want) == 2 and bad == [extra.rstrip("\n")]
    # the notes file as a line of the manifest: that is the place of the reasons
    (tmp_path / "ROUND4_FREEZE_NOTES.md").write_text("change 1: T3 band 0.06 for N2; reason: simulation S3\n")
    (tmp_path / "PROTOCOL_ROUND4.md").write_text("made-up protocol\n")
    monkeypatch.setattr(RL, "FREEZE_FILES", ("a.txt", "b.txt") + RL.REQUIRED_AT_THE_FREEZE)
    RL.MANIFEST.write_text(lines)
    RL.LOGBOOK.write_text(f"manifest {RL.sha256(RL.MANIFEST)}\n")
    st = RL.freeze_state(RL.sha256(RL.MANIFEST))
    assert st["holds"] is False and "not listed on the manifest: ['PROTOCOL_ROUND4.md', 'ROUND4_FREEZE_NOTES.md']" in " ".join(st["why"])
    RL.MANIFEST.write_text(lines + "".join(f"{RL.sha256(tmp_path / f)}  {f}\n" for f in RL.REQUIRED_AT_THE_FREEZE))
    RL.LOGBOOK.write_text(f"manifest {RL.sha256(RL.MANIFEST)}\n")
    assert RL.freeze_state(RL.sha256(RL.MANIFEST))["holds"] is True


def test_the_gate_not_met_with_a_ladder_file_that_holds_no_ladder_for_N1(tmp_path):
    """Review, stages lens. The path that the test takes after LOGBOOK.md entry 30 (the gate is not
    met): the config holds gate.met = false, the ladder file of the pilot holds a null ladder for
    N1, and set_state reads that file. No test handed set_state such a file before."""
    lf = tmp_path / "ladder_result_made_up.json"
    lf.write_text(json.dumps({"made_up": "not a pilot outcome", "families": [
        {"family": "N1", "ladder": None, "why": "the gate is not met: set N1 is not run and gets no ladder"},
        {"family": "N2", "ladder": [1e-4, 1.78e-4, 3.16e-4]}, {"family": "N3", "ladder": [1e-4, 1.78e-4, 3.16e-4]}]}, indent=1) + "\n")
    cfg = _ready_test_config()
    for name in ("N1", "N2", "N3"):
        cfg["sets"][name]["ladder"].update(file=str(lf), sha256=RL.sha256(lf))
    cfg["sets"]["N1"]["gate"].update(met=False, criterion_text="criterion b: 19 of 768, fails from 16")
    freeze = {"holds": True}
    assert RL.check_test_config(cfg) is True
    plan = RL.effective_plan(cfg)
    assert (plan["sets"]["N1"]["run"], plan["sets"]["N1"]["why_not_run"], plan["sets"]["N1"]["horizon_first_n"]) == (False, "gate", 8)
    assert RL.set_state(cfg, "N1", freeze, plan) == (False, "gate", None)
    run, why, lad = RL.set_state(cfg, "N2", freeze, plan)
    assert (run, why) == (True, None) and lad["rho_ladder"] == [1e-4, 1.78e-4, 3.16e-4] and lad["source"] == "pilot_ladder_file"
    # the entries of N1 are needed although N1 is not run: without its ladder checksum every stage of N1 refuses, and
    # stage anchor and stage cost call set_state for every set
    c2 = _change(cfg, lambda c: c["sets"]["N1"]["ladder"].update(sha256=None))
    assert "is not entered in the config" in refused(RL.set_state, c2, "N1", freeze)
    c2 = _change(cfg, lambda c: c["sets"]["N1"]["ladder"].update(sha256="0" * 64))
    assert "does not have the SHA-256 written in the config" in refused(RL.set_state, c2, "N1", freeze)
    # the gate and the ladder file must agree, both ways; a set without a gate needs a ladder
    assert "is met and its ladder file holds no ladder" in refused(RL.set_state, _change(cfg, lambda c: c["sets"]["N1"]["gate"].update(met=True)), "N1", freeze)
    lf2 = tmp_path / "ladder_with_N1.json"
    lf2.write_text(json.dumps({"families": [{"family": "N1", "ladder": [1e-4, 1e-3]}, {"family": "N2", "ladder": None}]}) + "\n")
    c3 = _change(cfg, lambda c: [c["sets"][n]["ladder"].update(file=str(lf2), sha256=RL.sha256(lf2)) for n in ("N1", "N2", "N3")])
    assert "is not met and its ladder file holds a ladder" in refused(RL.set_state, c3, "N1", freeze)
    assert "holds no ladder for set N2, which has no gate" in refused(RL.set_state, c3, "N2", freeze)
    assert "holds 0 entries for the family N3" in refused(RL.set_state, c3, "N3", freeze)
    # the cost rule with N1 not run: every term of N1 is 0 (lock section 10)
    res = RUN.cost_after_main(cfg, plan, {"N1": 0.0, "N2": 3600.0, "N3": 3600.0, "K": 3600.0, "U4": 3600.0},
                              {"N2": [(0, 36.0)], "N3": [(0, 36.0)]})
    assert res["terms"]["main_N1"] == 0.0 and res["terms"]["long_N1"] == 0.0 and res["horizon_first_n"]["N1"] == 0
    # the text of the set that is not run, and its folder
    obj = RL.write_not_run(cfg, tmp_path / "N1", "N1", "gate")
    assert obj["why"] == "gate" and "what_this_is" not in obj and [p.name for p in (tmp_path / "N1").iterdir()] == ["not_run.json"]


def test_the_horizon_tables_take_the_predicted_values_from_the_sealed_file(tmp_path):
    """Review, stages lens. The seal covers predictions.csv by line 1 and the inputs of the
    prediction by line 3; the horizon tables took P_R, P_V and the band of turns from
    predict.jsonl, whose predicted values no line covers. They are read from predictions.csv now."""
    cfg = rehearsal_config()
    out = tmp_path / "Xdev"
    made_up_folder(out, horizon=("dev-a",))
    write_main_runs(out, SHARES)
    plan = T.horizon_plan(out, cfg, "Xdev", {"n_periods_long": 8000, "horizons": [2000, 4000, 8000]})
    RL.write_json(out / "horizon_plan.json", plan, cfg)
    before = T.horizon_tables(out, cfg, "Xdev", first_n=1)[1][0]
    assert (before["P_R"], before["P_V"], before["turns_band"]) == (0.01, 0.012, "more than 40")
    # the reviewer's change: predicted values and the band of turns altered in predict.jsonl after the seal
    rows = RL.read_jsonl(out / "predict.jsonl")
    for r in rows:
        r["P_R"], r["P_V"], r["turns_band"] = r["P_R"] * 10, r["P_V"] * 10, "made up by the reviewer"
    (out / "predict.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    RL.check_seal(out, "Xdev", cfg)                            # the seal does not see it: line 3 holds the inputs only
    after = T.horizon_tables(out, cfg, "Xdev", first_n=1)[1][0]
    assert (after["P_R"], after["P_V"], after["turns_band"]) == (0.01, 0.012, "more than 40") and after == before
    assert T.horizon_plan(out, cfg, "Xdev", {"n_periods_long": 8000, "horizons": [2000, 4000, 8000]}) == plan
    # the sealed file itself changed: every stage that checks the seal refuses
    text = (out / "predictions.csv").read_text()
    (out / "predictions.csv").write_text(text.replace("more than 40", "20 to 40"))
    assert "predictions.csv" in refused(RL.check_seal, out, "Xdev", cfg)
    (out / "predictions.csv").write_text(text)
    import inspect
    for fn in (T.horizon_plan, T.horizon_tables):
        assert "predict.jsonl" not in inspect.getsource(fn) and "sealed_rows(run_dir)" in inspect.getsource(fn)


def test_no_selection_and_no_seal_is_written_into_a_folder_that_holds_neighbour_records(tmp_path):
    """Review, stages lens. Stage predict and stage seal took neighbours.jsonl as the only sign that
    neighbour runs exist; a seal could be written 'before any neighbour run' beside re-check or
    long records."""
    out = tmp_path / "Xdev"
    made_up_folder(out)
    for rec in RL.RECORD_FILE.values():
        (out / rec).write_text("")
        RUN.refuse_records_without_a_seal(out)                 # with the seal in the folder: no refusal
        (out / "predictions.sha256").rename(out / "kept")
        msg = refused(RUN.refuse_records_without_a_seal, out)
        assert msg.startswith("REFUSED") and rec in msg and "predictions.sha256 does not exist" in msg and "Nothing was written" in msg
        (out / "kept").rename(out / "predictions.sha256")
        (out / rec).unlink()
    (out / "predictions.sha256").unlink()
    RUN.refuse_records_without_a_seal(out)                     # no record and no seal: stage 1 may write
    import inspect
    for stage in (RUN.stage_predict, RUN.stage_seal):
        assert "refuse_records_without_a_seal(out)" in inspect.getsource(stage)
    assert set(RL.RECORD_FILE.values()) == {"neighbours.jsonl", "recheck_tol.jsonl", "neighbours_long.jsonl", "recheck_long.jsonl"}


def test_a_rehearsal_opens_no_list_whose_path_resolves_into_a_blind_folder(tmp_path):
    """Review, stages lens. check_rehearsal looked for the literal folder name; the rehearsal branch
    of served_list opened list.file without the blind guard."""
    cfg = rehearsal_config()
    cfg["sets"]["Kdev"]["list"]["file"] = "results/./131_round4_families/lists/K_test_records.json"
    assert RL.is_blind_path(cfg["sets"]["Kdev"]["list"]["file"])
    assert refused(RL.check_rehearsal, cfg).startswith("REFUSED")
    # served_list itself, without the check of the config before it: refused before anything is opened
    ctx = {"cfg": cfg, "sc": cfg["sets"]["Kdev"], "name": "Kdev", "freeze": {"holds": False}}
    assert refused(RUN.served_list, ctx).startswith("REFUSED to open")
    cfg["sets"]["Kdev"]["list"]["file"] = str(tmp_path / "elsewhere.json")
    assert "lies under the rehearsal root only" in refused(RUN.served_list, ctx)
