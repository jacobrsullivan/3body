"""Round 4, experiment 137: a trial of the whole path of the test, both halves, in a scratch tree.

STATUS: DEVELOPMENT PHASE of round 4 (27 December 2026), written by an AI research agent (task
label `pipeline-repair`) after the model of a reviewer's scratch script. Run on development orbits
only. Not reviewed. Nothing that it writes is a test result, and nothing that it writes says
anything about a family of round 4.

Why. After LOGBOOK.md entry 30 the test takes a path that the rehearsal on development stand-in
sets cannot take: the horseshoe gate is not met, the config holds `sets.N1.gate.met = false`, the
ladder file of the pilot holds no ladder for N1, and set N1 is not run. A rehearsal config must
hold its ladders itself, and `set_state` refuses a ladder together with a gate that is not met.
The run stages and the analysis had also never run together under phase "test": the stages were
tried that way on development orbits (rehearse_guards.py), the analysis on made-up tables.

What it does. It builds a scratch tree that stands for the campaign folder and runs every stage
of r4_run.py in it with a config of phase "test": stage 1 with both codes, the seals, the anchor,
the neighbour runs, the re-check, the tables, the horizon plan, the second decision point, the
long runs, their re-check, the horizon tables, the analysis of every set and the conclusion. The
guards are those of a test run; what they read is made up:

  the tree        <scratch>/tree. `src`, `notes`, `env`, every experiment folder but two and
                  `results/110_round3_test` (the round-3 test record, development data, read only),
                  `results/132_round4_rule`, `results/134_round4_sims` are links to the campaign
                  folder. `experiments/137_round4_test` is a COPY of this folder.
                  `experiments/131_round4_families` holds links to its files WITHOUT r4f_lists.py,
                  the module that serves the lists of the test families. The tree holds no
                  `results/131_round4_families` and no pilot outcome.
  the logbook     a copy of LOGBOOK.md in the tree; the lines with the made-up manifest, the anchor
                  and the seals are appended to that copy. The campaign's LOGBOOK.md is read once.
  the manifest    made up, in the tree: every file of r4_lib.FREEZE_FILES that exists in the tree,
                  with a made-up PROTOCOL_ROUND4.md and a made-up ROUND4_FREEZE_NOTES.md. Not in
                  the tree and not listed: the list and label files of the test families, the
                  module that serves them, and the two files under data/ of the first freeze (the
                  tree holds no data folder, so nothing under a sealed folder can be reached).
  the config      the tree's copy of config_round4.json, filled as the coordinator fills it before
                  the freeze, with made-up values: the gate NOT met with a criterion text in the
                  form of lock section 6, T3 bands, the checksum of the ladder file, figures of the
                  simulations and fixed readings. Ladders of four rungs and horizon lists of one
                  orbit to 8,000 periods keep the trial short.
  the ladder file made up, in the tree, in the place of the pilot's file: no ladder for N1, a
                  ladder of four rungs for N2 and N3.
  the lists       made up: the function that serves a list is replaced inside the process by one
                  that serves a few development orbits of the round-3 test sets L, U and H and one
                  candidate that is "not built". No list, label file or pilot file of a round-4
                  family is opened, and no id of a round-4 list exists in the run.

What it checks: the pre-freeze check of the config (r4_lib.check_test_config and effective_plan,
which open no file); the refusal before the manifest exists; the refusal of another config than
the one that the manifest lists; that every stage of N1 ends with exit code 0 and leaves nothing
but not_run.json; that the anchor lists N1 as not run; that every cost term of N1 is 0; that the
analysis runs under phase "test" on tables that the stages wrote under phase "test"; that the
conclusion prints the sentence of the set that the gate kept out and names the criterion; that no
sentence carries the mark of a rehearsal (the path is that of a test run) and that the module
r4f_lists was never loaded.

The record is written to results/137_round4_test/rehearsal_dev/_test_path_trial/ with the words
"rehearsal on development orbits". The sentences that the trial prints stay in the scratch tree,
beside a file that says what they are; they name sets N2, N3, K and U4 and rest on development
orbits of round 3. The script refuses once ROUND4_FREEZE_MANIFEST.txt exists in the campaign
folder.

Run from the campaign folder (10 to 20 minutes of wall time with 4 worker processes):

    PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/137_round4_test/rehearse_test_path.py \\
        --scratch <an empty folder outside the campaign folder> [--workers 4]
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import shutil
import subprocess
import sys
import time

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MARKER = "THIS_IS_A_SCRATCH_TREE_OF_A_TRIAL_ON_DEVELOPMENT_ORBITS.txt"
WHAT = "rehearsal on development orbits"
MARKER_TEXT = ("A scratch tree written by experiments/137_round4_test/rehearse_test_path.py. It stands for the campaign folder in a trial of "
               "the path of a test run on DEVELOPMENT orbits of the round-3 test record, with a made-up manifest, a copy of the logbook, a "
               "made-up ladder file and made-up lists. No file here is a result of round 4, and no sentence here says anything about a "
               "family of round 4, whatever set it names.\n")
CRITERION = "criterion b: 19 of 768, fails from 16"      # the form of lock section 6; the numbers are those of LOGBOOK.md entry 30
RECORD_DIR = ROOT / "results" / "137_round4_test" / "rehearsal_dev" / "_test_path_trial"


# ---------------------------------------------------------------------------------------------
# outside: build the tree, start the trial inside it, keep the record
# ---------------------------------------------------------------------------------------------
def build_tree(tree):
    (tree / "experiments").mkdir(parents=True)
    (tree / "results" / "137_round4_test").mkdir(parents=True)
    (tree / MARKER).write_text(MARKER_TEXT)
    for name in ("src", "notes", "env"):
        os.symlink(ROOT / name, tree / name)
    for d in sorted((ROOT / "experiments").iterdir()):
        if d.name in ("137_round4_test", "131_round4_families"):
            continue
        os.symlink(d, tree / "experiments" / d.name)
    # the folder of the generators WITHOUT the module that serves the lists of the test families
    (tree / "experiments" / "131_round4_families").mkdir()
    for f in sorted((ROOT / "experiments" / "131_round4_families").iterdir()):
        if f.is_file() and f.name != "r4f_lists.py":
            os.symlink(f, tree / "experiments" / "131_round4_families" / f.name)
    (tree / "experiments" / "137_round4_test").mkdir()
    for f in sorted(HERE.iterdir()):
        if f.is_file():
            shutil.copy2(f, tree / "experiments" / "137_round4_test" / f.name)
    for name in ("110_round3_test", "132_round4_rule", "134_round4_sims"):
        os.symlink(ROOT / "results" / name, tree / "results" / name)
    shutil.copy2(ROOT / "LOGBOOK.md", tree / "LOGBOOK.md")
    shutil.copy2(ROOT / "PREPILOT_LOCK_ROUND4.md", tree / "PREPILOT_LOCK_ROUND4.md")
    (tree / "PROTOCOL_ROUND4.md").write_text("MADE UP for a trial on development orbits: this file stands in the place of the protocol of round 4.\n")
    (tree / "ROUND4_FREEZE_NOTES.md").write_text("MADE UP for a trial on development orbits: this file stands in the place of the notes of the freeze.\n")
    assert not (tree / "results" / "131_round4_families").exists() and not (tree / "results" / "133_round4_pilot").exists()
    assert not (tree / "experiments" / "131_round4_families" / "r4f_lists.py").exists()


def outside(a):
    scratch = pathlib.Path(a.scratch).resolve()
    if (ROOT / "ROUND4_FREEZE_MANIFEST.txt").exists():
        raise SystemExit("REFUSED: ROUND4_FREEZE_MANIFEST.txt exists in the campaign folder. This trial belongs to the time before the "
                         "round-4 freeze. Nothing was run.")
    if (ROOT / MARKER).exists():
        raise SystemExit("REFUSED: this copy of the script lies in a scratch tree; start the trial from the campaign folder.")
    if ROOT.resolve() == scratch or ROOT.resolve() in scratch.parents:
        raise SystemExit("REFUSED: the scratch folder must lie outside the campaign folder")
    tree = scratch / "tree"
    if tree.exists():
        raise SystemExit(f"REFUSED: {tree} exists; give an empty scratch folder")
    logbook_before = (ROOT / "LOGBOOK.md").read_text()
    test_run_before = (ROOT / "results" / "137_round4_test" / "test_run").exists()
    build_tree(tree)
    inner = tree / "experiments" / "137_round4_test" / "rehearse_test_path.py"
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    env.pop("RFI_UNSEAL_LOCKBOX", None)
    t0 = time.time()
    with open(scratch / "trial_console.txt", "w") as fh:
        rc = subprocess.run([sys.executable, "-B", str(inner), "--inside", "--workers", str(a.workers)], cwd=str(tree), env=env,
                            stdout=fh, stderr=subprocess.STDOUT).returncode
    rec_file = tree / "trial_record.json"
    if rc or not rec_file.exists():
        tail = (scratch / "trial_console.txt").read_text()[-3000:]
        raise SystemExit(f"STOPPED: the trial inside the tree ended with exit code {rc}; console: {scratch / 'trial_console.txt'}\n{tail}")
    rec = json.loads(rec_file.read_text())
    # nothing of the campaign changed, and none of the checksums of the trial stands in its logbook
    logbook_after = (ROOT / "LOGBOOK.md").read_text()
    in_real = [k for k, v in rec["checksums_of_the_trial"].items() if v and v in logbook_after]
    assert not in_real, f"a checksum of the trial stands in the logbook of the campaign: {in_real}"
    assert not (ROOT / "ROUND4_FREEZE_MANIFEST.txt").exists()
    assert (ROOT / "results" / "137_round4_test" / "test_run").exists() == test_run_before
    rec.update({"what_this_is": WHAT, "scratch_tree": str(tree), "console": str(scratch / "trial_console.txt"),
                "wall_seconds_in_all": time.time() - t0,
                "logbook_of_the_campaign_changed_while_the_trial_ran": logbook_after != logbook_before,
                "checksums_of_the_trial_that_stand_in_the_logbook_of_the_campaign": 0})
    RECORD_DIR.mkdir(parents=True, exist_ok=True)
    (RECORD_DIR / "test_path_trial.json").write_text(json.dumps({"what_this_is": WHAT, **{k: v for k, v in rec.items() if k != "what_this_is"}}, indent=1) + "\n")
    n_ref = sum(1 for s in rec["steps"] if str(s["outcome"]).startswith("refused"))
    print(f"trial of the whole test path with the gate not met: {len(rec['steps'])} steps, {n_ref} refusals shown, "
          f"{rec['wall_seconds_of_the_trial']:.0f} s; record: {(RECORD_DIR / 'test_path_trial.json').relative_to(ROOT)}", flush=True)
    return 0


# ---------------------------------------------------------------------------------------------
# inside the tree
# ---------------------------------------------------------------------------------------------
def bracket(ladder, r50, n=4):
    """n consecutive stored rungs around a stored radius: one below the crossing pair, the pair,
    one above (clipped to the ladder)."""
    i = max(j for j, r in enumerate(ladder) if r <= r50)
    lo = max(0, min(i - 1, len(ladder) - n))
    return [float(r) for r in ladder[lo:lo + n]]


def inside(a):
    if not (ROOT / MARKER).exists():
        raise SystemExit("REFUSED: --inside is for the copy of this script in a scratch tree; start the trial without it.")
    import r4_lib as RL
    import r4_run as RUN
    assert RL.ROOT == ROOT and not (ROOT / "results" / "131_round4_families").exists()
    E = HERE
    W = str(a.workers)
    R3 = ROOT / "results" / "110_round3_test" / "test_run"
    steps = []
    t_start = time.time()

    def note(what, outcome, text=""):
        steps.append({"step": len(steps) + 1, "what": what, "outcome": str(outcome), "text": str(text)[:500]})
        print(f"[{len(steps):2d}] {what}: {outcome}" + (f" | {str(text)[:200]}" if text else ""), flush=True)

    def run(stage, *more, set_name=None, config=None):
        argv = ["--config", str(config or (E / "config_round4.json")), "--stage", stage, "--workers", W] + (["--set", set_name] if set_name else []) + list(more)
        try:
            return "exit %s" % RUN.main(argv)
        except SystemExit as e:
            return "REFUSED OR STOPPED: " + str(e)[:500]

    # ---- development orbits of the round-3 test record that stand in the place of the lists ----
    def dev(set3, n_scope, n_unst, skip=0):
        d = R3 / set3
        sel = RL.read_json(d / "selection.json")["entries"]
        sc = [e["id"] for e in sel if e["selected"] and e.get("group") == "in_scope"][skip:skip + n_scope]
        un = [e["id"] for e in sel if e["selected"] and e.get("group") in ("unstable", "linearly_unstable")][:n_unst]
        prep = {r["id"]: r for r in RL.read_jsonl(d / "prep.jsonl")}
        prow = {r["orbit_id"]: r for r in RL.read_csv_rows(d / "predictions.csv")[1]}
        trow = {r["orbit_id"]: r for r in RL.read_csv_rows(d / "orbit_table.csv")[1]}
        ladder = RL.read_json(d / "tables_meta.json")["rho_ladder"]
        return un + sc, sc, prep, prow, trow, ladder

    GIVEN = {
        "K": ("L", 0, lambda r: {"beta": float(r["beta"]), "q_m3_over_m2": float(r["q"]), "eccentricity": float(r["e"])}),
        "U4": ("U", 0, lambda r: {"q_in_m3_over_m2": float(r["q_in"]), "q_out_m1_over_pair": float(r["q_out"]), "X_nominal_period_ratio": float(r["X"])}),
        "N2": ("H", 0, lambda r: {"m_in": float(r["q_in"]), "m_out": float(r["q_out"]), "eps_in": float(r["X"]) - 5.0}),
        "N3": ("U", 10, lambda r: {"resonance": "2:1" if float(r["X"]) < 5 else "3:1", "m_in": float(r["q_in"]), "m_out": float(r["q_out"]),
                                   "eps_in": float(r["X"]) - 6.0, "sign_out": 1, "side": -1}),
    }
    SERVED, LADDERS = {}, {}
    for name, (set3, skip, giv) in GIVEN.items():
        ids, sc, prep, prow, trow, stored = dev(set3, 2, 1, skip)
        assert not any(RL.is_r4_id(i) for i in ids) and len(sc) == 2
        r50 = float(trow[sc[0]]["rho50_v2_final"])
        assert trow[sc[0]]["rho50_code_v2_final"] == "0"
        LADDERS[name] = bracket(stored, r50)
        cands = [{"id": "made-up-0", "draw_index": 0, "closure_state": "not_built"}]
        rows = {}
        for i in ids:
            cands.append({"id": i, "draw_index": len(cands), "closure_state": "closed_as_generated", "period": prep[i]["work"]["period"]})
            rows[i] = {"record": dict(prep[i]["work"], given=giv(prow[i])), "closed_by_preparation": False,
                       "closure_generated": prep[i]["refine"]["closure_used"]}
        SERVED[name] = (cands, rows, {"source": f"made-up served list of development orbits (round-3 test set {set3}); trial of the test path"})

    def served(ctx):
        if ctx["name"] not in SERVED:
            raise SystemExit("the served list of a set that is not run was asked for: " + ctx["name"])
        return SERVED[ctx["name"]]

    RUN.served_list = served

    # ---- the made-up ladder file in the place of the pilot's: no ladder for N1 ----------------
    lf = ROOT / "results" / "133_round4_pilot" / "pilot" / "ladder_result.json"
    lf.parent.mkdir(parents=True)
    lf.write_text(json.dumps({"made_up": "for a trial on development orbits; not a pilot outcome", "families": [
        {"family": "N1", "ladder": None, "why": "the gate is not met: set N1 is not run and gets no ladder"},
        {"family": "N2", "ladder": LADDERS["N2"]}, {"family": "N3", "ladder": LADDERS["N3"]}]}, indent=1) + "\n")

    # ---- the config of the tree, filled as before the freeze, with made-up values --------------
    cf = E / "config_round4.json"
    cfg = json.loads(cf.read_text())
    for n in ("N1", "N2", "N3"):
        cfg["sets"][n]["t3"].update(band=0.06, words_ahead_and_behind_withdrawn=False)
        cfg["sets"][n]["ladder"]["sha256"] = RL.sha256(lf)
    cfg["sets"]["N1"]["gate"].update(met=False, criterion_text=CRITERION)
    for n in ("K", "U4"):
        cfg["sets"][n]["ladder"]["rho_ladder"] = LADDERS[n]
    for n in ("N2", "N3"):
        cfg["sets"][n]["horizon"] = {"first_n": 1, "n_periods": 8000, "horizons": [2000, 4000, 8000]}
    cfg["simulation_figures"].update({
        "S1": {"by_quota": {"64": {"sd": 0.05, "p_lo": 0.3, "p_hi": 0.6}, "48": {"sd": 0.06, "p_lo": None, "p_hi": None}}},
        "S2": {"clause": "MADE UP for a trial: a clause in the place of the clause of simulation S2"},
        "S5": {"clause_K": None, "clause_C": None, "no_figure_by_the_rule_of_row_S5": {"K": 0.05, "C": 0.9}}})
    rule = {"x": [["m_in", "log10"], ["m_out", "log10"], ["eps_in", "id"]], "intercept": -1.0, "coefficients": [0.1, 0.1, 0.1]}
    cfg["fixed_readings"].update({"one_radius_from_all_development_families": 0.1,
                                  "label_rule_fitted_on_pilot_orbits": {"N1": None, "N2": dict(rule), "N3": dict(rule)}})
    cfg["analysis"]["n_boot"], cfg["analysis"]["n_shuffles"] = 500, 100
    cf.write_text(json.dumps(cfg, indent=1) + "\n")

    # ---- the pre-freeze check of the config: it opens no file ----------------------------------
    c0, cpath, csha = RL.load_config(str(cf))
    ok = RL.check_test_config(c0)
    plan = RL.effective_plan(c0)
    state = {k: (v["run"], v["why_not_run"]) for k, v in plan["sets"].items()}
    assert ok is True and state["N1"] == (False, "gate") and all(state[k] == (True, None) for k in ("K", "U4", "N2", "N3")), state
    note("check_test_config and effective_plan on the filled config, before any manifest exists", "passed", state)
    bad = json.loads(cf.read_text())
    bad["sets"]["N1"]["gate"]["criterion_text"] = "criterion b (typed by hand)"
    try:
        RL.check_test_config(bad)
        raise AssertionError("a criterion text that is not a form of the lock passed")
    except SystemExit as e:
        note("check_test_config with a criterion text that is not a form of lock section 6", "refused", e)
    r = run("predict", "--manifest-sha256", "0" * 64, set_name="N1")
    assert "does not exist" in r, r
    note("stage predict of N1 before the manifest exists", "refused", r)

    # ---- the made-up manifest ------------------------------------------------------------------
    listed = tuple(f for f in RL.FREEZE_FILES if (ROOT / f).exists())
    left_out = [f for f in RL.FREEZE_FILES if f not in listed]
    assert all(f.startswith(("results/131_round4_families/", "experiments/131_round4_families/r4f_lists.py", "data/")) for f in left_out), left_out
    RL.FREEZE_FILES = listed
    RL.MANIFEST.write_text("".join(f"{RL.sha256(ROOT / f)}  {f}\n" for f in listed))
    M = RL.sha256(RL.MANIFEST)
    r = run("predict", "--manifest-sha256", M, set_name="K")
    assert "does not stand in LOGBOOK.md" in r, r
    note("stage predict of K, the SHA-256 of the manifest is not in the copy of the logbook", "refused", r)
    with open(RL.LOGBOOK, "a") as fh:
        fh.write(f"\n[scratch copy; trial of the test path on development orbits] made-up manifest {M}\n")
    MA = ["--manifest-sha256", M]
    note("the made-up manifest", "written",
         f"{len(listed)} of the {len(listed) + len(left_out)} files of FREEZE_FILES exist in the tree and are listed; the {len(left_out)} that "
         "are not are the list files and label files of the test families, the module that serves them, and the two files under "
         "data/ of the first freeze (the tree holds no data folder)")
    other = E / "other_test_config_not_on_the_manifest.json"
    oc = json.loads(cf.read_text())
    oc["sets"]["K"]["quota"]["deciding"] = 5
    other.write_text(json.dumps(oc, indent=1) + "\n")
    r = run("predict", *MA, set_name="K", config=other)
    assert "the config in use is not the config that the manifest lists" in r and not RL.TEST_ROOT.exists(), r
    note("stage predict of K with another config of phase 'test' than the one that the manifest lists", "refused; nothing was written", r)
    other.unlink()

    # ---- stage 1 of every set, the anchor --------------------------------------------------------
    ORDER = ["K", "U4", "N2", "N3", "N1"]
    for s in ORDER:
        for st in ("predict", "second_code", "seal"):
            r = run(st, *MA, set_name=s)
            assert r == "exit 0", (s, st, r)
        if s != "N1":
            sel = RL.read_json(RL.TEST_ROOT / s / "selection.json")
            assert "what_this_is" not in sel and sel["phase"] == "test" and sel["selected_by_role"] == {"linearly_unstable": 1, "deciding": 2}, sel["selected_by_role"]
            note(f"stage 1 of set {s} (predict, second_code, seal)", "ran",
                 {"walked": sel["n_walked"], "selected": sel["selected_by_role"], "ladder": sel["ladder"]["rho_ladder"], "ladder source": sel["ladder"]["source"],
                  "hierarchy flags of the registered rule": [e["hierarchical"] for e in sel["entries"] if e["selected"]] if s == "N2" else None})
    n1_files = sorted(p.name for p in (RL.TEST_ROOT / "N1").iterdir())
    assert n1_files == ["not_run.json"], n1_files
    note("stage 1 of set N1 (predict, second_code, seal): each ends with exit code 0", "the set is not run (gate)", f"files of its folder: {n1_files}")
    r = run("anchor", *MA)
    assert r == "exit 0", r
    anc = RL.read_json(RL.TEST_ROOT / "seals_anchor.json")
    A = RL.sha256(RL.TEST_ROOT / "seals_anchor.json")
    assert sorted(anc["seals"]) == ["K", "N2", "N3", "U4"] and anc["sets_not_run"] == {"N1": "gate"} and anc["config_sha256"] == csha
    note("stage anchor", "ran", {"seals": sorted(anc["seals"]), "sets_not_run": anc["sets_not_run"]})
    r = run("neighbours", *MA, "--anchor", A, set_name="K")
    assert "does not stand in LOGBOOK.md" in r, r
    note("stage neighbours of K before the anchor and the seals stand in the copy of the logbook", "refused", r)
    with open(RL.LOGBOOK, "a") as fh:
        fh.write(f"[scratch copy; trial] anchor {A}\n" + "".join(f"[scratch copy; trial] seal of set {k} {v}\n" for k, v in anc["seals"].items()))
    AA = MA + ["--anchor", A]

    # ---- main runs, re-check, tables, plan, the second decision point, long runs ----------------
    for s in ORDER:
        for st in ("neighbours", "recheck", "tables"):
            r = run(st, *AA, set_name=s)
            assert r == "exit 0", (s, st, r)
    note("stages neighbours, recheck, tables of K, U4, N2, N3; of N1 each ends with exit code 0 and computes nothing", "ran",
         {s: len(RL.read_jsonl(RL.TEST_ROOT / s / "neighbours.jsonl")) for s in ORDER if s != "N1"})
    for s in ("N2", "N3", "N1"):
        assert run("horizon_plan", *AA, set_name=s) == "exit 0"
    plans = {s: [(o["id"], o["planned"], o["rungs"]) for o in RL.read_json(RL.TEST_ROOT / s / "horizon_plan.json")["orbits"]] for s in ("N2", "N3")}
    assert all(len(p) == 1 and p[0][1] for p in plans.values()), plans
    note("stage horizon_plan of N2, N3 and N1", "ran", plans)
    assert run("cost", *AA) == "exit 0"
    cost = RL.read_json(RL.TEST_ROOT / "cost_after_main.json")
    assert cost["terms"]["main_N1"] == 0.0 and cost["terms"]["long_N1"] == 0.0 and cost["horizon_first_n"]["N1"] == 0
    assert cost["ceiling_cpu_hours"] == 240.0 and cost["cuts_applied_after_the_main_runs"] == []
    note("stage cost (the second decision point)", "ran; every term of N1 is 0",
         {"projection": round(cost["terms"]["projection"], 3), "horizon_first_n": cost["horizon_first_n"]})
    for s in ("N2", "N3", "N1"):
        for st in ("long", "recheck_long", "horizon_tables"):
            r = run(st, *AA, set_name=s)
            assert r == "exit 0", (s, st, r)
    note("stages long, recheck_long, horizon_tables of N2, N3 and N1", "ran",
         {s: len(RL.read_jsonl(RL.TEST_ROOT / s / "neighbours_long.jsonl")) for s in ("N2", "N3")})
    assert sorted(p.name for p in (RL.TEST_ROOT / "N1").iterdir()) == ["not_run.json"]
    t_stages = time.time() - t_start

    # ---- the analysis and the conclusion, under phase "test", on what the stages wrote ----------
    lines = {}
    for s in ORDER:
        r = run("analyse", *AA, set_name=s)
        assert r == "exit 0", (s, r)
        if s != "N1":
            an = RL.read_json(RL.TEST_ROOT / s / "analysis" / f"r4_analysis_{s}.json")
            assert "what_this_is" not in an and an["inputs"]["phase"] == "test" and an["inputs"]["manifest_sha256"] == M
            assert an["inputs"]["seal"] == anc["seals"][s] and "rehearsal_mark" not in an["sentences"] and an["absent_clauses"] == []
            lines[s] = {"deciding_scored": an["counts"]["deciding_scored"], "uninformative": an["uninformative"]["condition_1"]}
    note("stage analyse of every set (phase 'test'; tables written by the stages under phase 'test')", "ran", lines)
    r = run("conclude", *AA)
    assert r == "exit 0", r
    con = RL.read_json(RL.TEST_ROOT / "r4_conclusion.json")
    text = (RL.TEST_ROOT / "r4_conclusion.md").read_text()
    gate_sentence = f"Set N1 was not run because the criteria of the horseshoe gate were not met ({CRITERION})."
    assert con["sets"]["N1"]["run"] is False and con["sentences_of_the_sets"]["N1"] == gate_sentence
    for f in ("R", "V"):
        assert con["patterns"][f]["letter"] in ("F", "G") and f"were not met ({CRITERION})" in con["patterns"][f]["sentence"]
    assert "[rehearsal" not in text and "what_this_is" not in con and con["manifest_sha256"] == M and con["anchor_sha256"] == A
    assert "Every set: one body holds at least 0.9 of the mass" in text
    hz = con["horizon"]
    assert hz["N1"]["read"] is False and hz["conditions"]["N1"].get("not_run") is True
    note("stage conclude", "ran",
         {"patterns": {f: con["patterns"][f]["letter"] for f in ("R", "V")}, "sentence of set N1": gate_sentence,
          "horizon families entering": hz["families_entering"], "left out": hz["left_out"], "N1 horizon reading": hz["N1"]})
    assert sorted(p.name for p in (RL.TEST_ROOT / "N1").iterdir()) == ["not_run.json"]
    note("files of the folder of N1 after every stage", "not_run.json and nothing else")
    assert "r4f_lists" not in sys.modules
    r4_ids = [i for s in SERVED for i in SERVED[s][1] if RL.is_r4_id(i)]
    assert not r4_ids
    note("the module that serves the lists of the test families", "never loaded; no id of a round-4 list in the run")
    (RL.TEST_ROOT / MARKER).write_text(MARKER_TEXT)
    record = {
        "what_this_is": WHAT,
        "status": "REHEARSAL ON DEVELOPMENT ORBITS: a trial of the whole path of a test run (phase 'test') with the horseshoe gate not met, "
                  "in a scratch tree, with a made-up manifest, a copy of LOGBOOK.md, a made-up ladder file and made-up lists of "
                  "development orbits of the round-3 test sets L, U and H. Nothing here is a test result.",
        "script": "experiments/137_round4_test/rehearse_test_path.py",
        "criterion_text_typed_into_the_config": CRITERION,
        "development_orbits": {s: list(SERVED[s][1]) for s in SERVED},
        "ladders_of_the_trial": LADDERS,
        "files_of_FREEZE_FILES_that_the_tree_does_not_hold": left_out,
        "checksums_of_the_trial": {"manifest": M, "anchor": A, **{f"seal_{k}": v for k, v in anc["seals"].items()}},
        "cost_terms": cost["terms"],
        "steps": steps,
        "wall_seconds_of_the_run_stages": t_stages, "wall_seconds_of_the_trial": time.time() - t_start, "workers": int(a.workers),
        "written": RL.utc_now(),
        "code_sha256": {f: RL.sha256(ROOT / f) for f in listed if f.startswith("experiments/137_round4_test/")},
    }
    (ROOT / "trial_record.json").write_text(json.dumps(RL.jsonable(record), indent=1) + "\n")
    print(f"trial done: {len(steps)} steps", flush=True)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--scratch", help="an empty folder outside the campaign folder")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--inside", action="store_true", help="used by the script itself, for its copy inside the scratch tree")
    a = ap.parse_args(argv)
    if a.inside:
        if str(HERE) not in sys.path:
            sys.path.insert(0, str(HERE))
        return inside(a)
    if not a.scratch:
        raise SystemExit("give --scratch with an empty folder outside the campaign folder")
    return outside(a)


if __name__ == "__main__":
    sys.exit(main())
