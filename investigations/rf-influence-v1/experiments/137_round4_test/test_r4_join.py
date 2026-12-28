"""Experiment 137: tests of the join between the two halves of the round-4 pipeline.

STATUS: DEVELOPMENT PHASE of round 4 (27 December 2026), written by an AI research agent (task
label `rehearsal`). Made-up tables only; no orbit is computed on, no list, label file or pilot
file of a round-4 family is opened, and nothing is written inside the campaign folder (pytest's
temporary folder is used). Run from the campaign folder:

    PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B -m pytest experiments/137_round4_test/test_r4_join.py -q -p no:cacheprovider

The run stages (r4_lib, r4_workers, r4_run, r4_tables) and the analysis (r4_stats, r4_sentences,
r4_analyse, r4_conclude) import nothing from each other; the stages call the analysis through its
command line. The files that pass between them are therefore the only place where the two can
disagree. test_r4_stages.py and test_r4_analysis.py each write those files in their own way; the
tests here hand to the analysis what the functions of the stages write.
"""
from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

# the analysis first: experiments/132_round4_rule/ holds a module r4_stats too, and r4_lib puts
# that folder on the import path
import r4_stats as S  # noqa: E402
import r4_analyse as A  # noqa: E402
import r4_conclude as C  # noqa: E402
import rehearse_made_up as RM  # noqa: E402
import r4_lib as RL  # noqa: E402
import r4_run as RUN  # noqa: E402

STAGES = ("r4_lib.py", "r4_workers.py", "r4_run.py", "r4_tables.py")
ANALYSIS = ("r4_stats.py", "r4_sentences.py", "r4_analyse.py", "r4_conclude.py")


def test_the_two_halves_import_nothing_from_each_other():
    imp = re.compile(r"^\s*(?:import|from)\s+(r4_\w+)", re.M)
    for f in STAGES:
        named = set(imp.findall((HERE / f).read_text()))
        assert not named & {m[:-3] for m in ANALYSIS}, (f, named)
    for f in ANALYSIS:
        named = set(imp.findall((HERE / f).read_text()))
        assert not named & {m[:-3] for m in STAGES}, (f, named)


def test_the_statistics_are_those_of_this_folder_and_another_module_of_that_name_is_refused():
    assert pathlib.Path(S.__file__).resolve().parent == HERE
    other = ROOT / "experiments" / "132_round4_rule"
    assert (other / "r4_stats.py").exists(), "the module of the same name in experiment 132 is the reason for this test"
    code = f"import sys; sys.path[:0] = [{str(other)!r}, {str(HERE)!r}]; import r4_analyse"
    r = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True, cwd=str(ROOT))
    assert r.returncode != 0 and "was imported from another folder" in r.stderr, r.stderr[-300:]


def test_the_cost_file_of_the_stages_holds_what_the_conclusion_reads():
    cfg = RM.M.made_up_config()
    cost = RM.cost_file(cfg, **RM.CASES["case_C_cuts_after_the_main_runs_withdrawn_words_bounds"]["cost"])
    assert cost["ceiling_cpu_hours"] == cfg["cost_rule"]["ceiling_cpu_hours"] == 240.0
    assert cost["cuts_applied_after_the_main_runs"] == [1, 3]
    assert set(cost["horizon_first_n"]) == {"N1", "N2", "N3"} and cost["horizon_first_n"] == {"N1": 0, "N2": 16, "N3": 16}
    done = [s["cuts_applied_after_the_main_runs"] for s in cost["steps"]]
    assert done == [[], [1], [1, 3]] and all("projection" in s["terms"] for s in cost["steps"])
    # the projection at which a cut is applied is that of the step before it, and it lies above the ceiling
    assert cost["steps"][0]["terms"]["projection"] > 240 and cost["steps"][1]["terms"]["projection"] > 240
    assert cost["steps"][2]["terms"]["projection"] <= 240 and cost["terms"] == cost["steps"][2]["terms"]


def test_the_plan_in_force_of_the_stages_holds_what_the_analysis_reads():
    plan = RL.effective_plan(RM.M.made_up_config(gate=False, criterion=RM.CRITERION, cuts=(1, 2, 3, 4, 5)))
    assert {n: (p["run"], p["why_not_run"]) for n, p in plan["sets"].items()} == {
        "K": (True, None), "U4": (False, "cut 2"), "N2": (True, None), "N3": (True, None), "N1": (False, "gate")}
    assert plan["sets"]["N3"]["quota"]["deciding"] == 48 and plan["sets"]["N3"]["condition_1_min_deciding_scored"] == 30
    assert plan["sets"]["N2"]["quota"]["deciding"] == 64 and plan["sets"]["N2"]["condition_1_min_deciding_scored"] == 40
    assert plan["sets"]["K"]["condition_1_min_deciding_scored"] == 20
    assert [plan["sets"][n]["horizon_first_n"] for n in ("N1", "N2", "N3", "K")] == [0, 16, 16, 0]
    assert set(RL.NOT_RUN_TEXT) == {"gate", "cut 2"}            # the two reasons that the conclusion knows


def test_the_second_rehearsal_reaches_every_branch(tmp_path, capsys):
    """rehearse_made_up.py in a temporary folder: three made-up runs through the command lines of
    the analysis, with the plan, the cost file and the text of a set that is not run written by
    the functions of the stages. The script stops when a branch is not reached."""
    assert RM.main(base=tmp_path / "made_up_outcomes") == 0
    br = json.loads((tmp_path / "made_up_outcomes" / "BRANCHES.json").read_text())["branches"]
    assert len(br) == 24 and all(b["text"] for b in br)
    keys = " ".join(b["branch"] for b in br)
    for word in ("the gate failed", "the one-set mark", "cut to 48", "uninformative", "narrow set", "abstains on more than 5 %",
                 "not decided within tolerance", "second decision point", "withdrawn", "neither side", "differ in status",
                 "follows the H2 sentence", "Every set", "left out of the horizon part"):
        assert word in keys, word
    out = capsys.readouterr().out
    assert "conclusion: form R: pattern F; form V: pattern F; combination: both; named rule: V" in out
    assert "conclusion: form R: pattern E; form V: pattern F; combination: neither; named rule: none" in out


def test_the_two_halves_hold_the_same_guards_on_the_config():
    """Added after the reviews of 27 December 2026. The run stages and the analysis import nothing
    from each other, so each holds its own copy of three checks on the config; the copies must
    agree: the one config of a test run, the entries that fixed sentences need, and the forms of
    the slot {criterion}."""
    import copy
    import r4_sentences as T
    assert RL.TEST_CONFIG == A.TEST_CONFIG == "experiments/137_round4_test/config_round4.json"
    assert (RL.GATE_LIMITS, RL.GATE_B16, RL.GATE_RUNS_DID_NOT_END) == (T.GATE_LIMITS, T.GATE_B16, T.GATE_RUNS_DID_NOT_END)
    base = RM.M.with_made_up_figures(RM.M.made_up_config())
    changes = [lambda c: None,
               lambda c: c["simulation_figures"].update(S1=None),
               lambda c: c["simulation_figures"]["S1"]["by_quota"]["64"].update(sd=None),
               lambda c: c["simulation_figures"]["S1"]["by_quota"]["64"].update(p_hi=None),
               lambda c: c["simulation_figures"].update(S2={"clause": ""}),
               lambda c: c["simulation_figures"].update(S5=None),
               lambda c: c["simulation_figures"]["S5"].update(no_figure_by_the_rule_of_row_S5={"K": 0.0005}),
               lambda c: c["fixed_readings"].update(one_radius_from_all_development_families=None),
               lambda c: c["fixed_readings"]["label_rule_fitted_on_pilot_orbits"].update(N2=None),
               lambda c: c["cost_rule"].update(cuts_applied_before_the_freeze=[{"cut": i, "projected_cpu_hours": 250.0} for i in (1, 2, 3, 4, 5)]),
               lambda c: c["sets"]["N1"]["gate"].update(met=False, criterion_text="criterion b: 19 of 768, fails from 16")]
    seen = set()
    for ch in changes:
        cfg = copy.deepcopy(base)
        ch(cfg)
        plan = RL.effective_plan(cfg)
        a, b = RL.simulation_entries_problems(cfg, plan), A.simulation_entries_problems(cfg, plan)
        assert a == b, (a, b)
        seen.add(len(a))
    assert 0 in seen and len(seen) > 2
    bare = RM.M.made_up_config()
    assert len(RL.simulation_entries_problems(bare, RL.effective_plan(bare))) == 10
    # config_round4.json as it stands: the entries are null, and both halves say so
    import json
    real = json.loads((HERE / "config_round4.json").read_text())
    for name in ("N1",):
        real["sets"][name]["gate"]["met"] = True
    plan = RL.effective_plan(real)
    assert RL.simulation_entries_problems(real, plan) == A.simulation_entries_problems(real, plan)


def test_the_two_trial_scripts_refuse_once_the_freeze_manifest_exists(tmp_path, monkeypatch):
    """Added after the reviews of 27 December 2026 (blindness-and-sims lens). rehearse_guards.py
    points the manifest, the logbook and the list of frozen files of r4_lib elsewhere inside its
    process, and rehearse_test_path.py builds a tree with a made-up manifest; both belong to the
    time before the freeze. The campaign folder is not touched: the module's own ROOT is pointed
    at a temporary folder that holds a file of the manifest's name."""
    import pytest
    import rehearse_guards as G
    import rehearse_test_path as P
    (tmp_path / "ROUND4_FREEZE_MANIFEST.txt").write_text("made up\n")
    for mod in (G, P):
        monkeypatch.setattr(mod, "ROOT", tmp_path)
        with pytest.raises(SystemExit, match="REFUSED: ROUND4_FREEZE_MANIFEST.txt exists in the campaign folder"):
            mod.main(["--scratch", str(tmp_path / "scratch")])
    assert not (tmp_path / "scratch").exists()
    # the copy of the trial script inside a scratch tree is started by the script itself, and by nobody else
    monkeypatch.setattr(P, "ROOT", tmp_path / "no_marker_here")
    with pytest.raises(SystemExit, match="--inside is for the copy of this script in a scratch tree"):
        P.main(["--inside"])
