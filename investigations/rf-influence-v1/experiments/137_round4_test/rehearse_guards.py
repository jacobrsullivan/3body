"""Round 4, experiment 137: a trial of the path of a test run, with a scratch copy of the logbook.

STATUS: DEVELOPMENT PHASE of round 4 (27 December 2026), written by an AI research agent (task
label `rehearsal`) after the model of the test
`test_the_path_of_a_test_run_on_development_orbits_with_a_made_up_freeze` of test_r4_stages.py.
Run on development orbits only. Not reviewed.

What it shows. The run stages are started in phase 'test' from `r4_run.main`, the function behind
the command line, and each guard that reads LOGBOOK.md is shown to refuse and then to let pass:

    the freeze     no manifest; a manifest whose SHA-256 does not stand in the logbook; no
                   --manifest-sha256; another SHA-256 than the one given; another config of
                   phase 'test' than the one that the manifest lists (added after the reviews of
                   27 December 2026)
    stage 2        no --anchor; the SHA-256 of seals_anchor.json not in the logbook; the seal of
                   the set not in the logbook
    after a start  a manifest that changed; a rule file that no longer has its listed SHA-256

and, once every checksum stands in the logbook, stage 1 with both codes, the seal, the anchor,
fresh neighbour runs, the re-check and the tables are run. The fresh neighbour runs are compared
with the stored round-3 records of the same orbits, rungs and draws outside the timing fields.

What is real and what is made up.
  - The logbook is a COPY of the campaign's LOGBOOK.md in a scratch folder outside the campaign
    folder; the lines "manifest ...", "anchor ...", "seal ..." are appended to that copy. The
    campaign's LOGBOOK.md is opened for reading only (once to copy it, and for its SHA-256 before
    and after). The coordinator may write an entry while the trial runs; the record then holds
    both checksums, and shows that none of the three checksums of the trial stands in the
    campaign's logbook.
  - The manifest is made up, in the same scratch folder: it lists the three rule files, the eight
    modules of the pipeline and config_round4.json with their SHA-256 of the moment. It is not
    the freeze manifest, and no file named ROUND4_FREEZE_MANIFEST.txt is written into the
    campaign folder. r4_lib.FREEZE_FILES is replaced by that list inside this process, because
    the registered list names the list files and label files of the test families, which this
    script must not open, not even for a checksum.
  - The output root of the test run is a folder in the scratch folder.
  - The served list is made up: the function that serves a round-4 list is replaced inside this
    process by one that serves development orbits of the round-3 test set L (the stand-in of
    control K) and two candidates without a record, one "not built" and one "not closed". No
    list, label file or pilot file of a round-4 family is opened; no id of a round-4 list exists
    in the run.
  - The ladder is the first rungs of the registered ladder of K (which is the stored ladder of
    set L), so that a stored record exists for every fresh run.

The record of the trial is written to
results/137_round4_test/rehearsal_dev/_guard_trial/guard_trial.json, with the words "rehearsal on
development orbits". The scratch folder is given with --scratch and must lie outside the campaign
folder.

The script refuses once ROUND4_FREEZE_MANIFEST.txt exists in the campaign folder: it points the
manifest, the logbook and the output root of r4_lib elsewhere inside its own process, and after
the freeze no process of the campaign does that (the stage tests of the time before the freeze
skip themselves in the same way).

Run from the campaign folder (about ten CPU minutes with the defaults):

    PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/137_round4_test/rehearse_guards.py \
        --scratch <a folder outside the campaign folder> [--workers 3] [--orbits 4] [--rungs 3]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import r4_lib as RL  # noqa: E402
import r4_run as RUN  # noqa: E402
import r4_workers as W  # noqa: E402

R3_L = ROOT / "results" / "110_round3_test" / "test_run" / "L"
RECORD = RL.REHEARSAL_ROOT / "_guard_trial" / "guard_trial.json"
LISTED = (RL.RULE_LIBRARY, RL.SECOND_CODE, RL.RULE_TEXT,
          "experiments/137_round4_test/r4_lib.py", "experiments/137_round4_test/r4_workers.py",
          "experiments/137_round4_test/r4_run.py", "experiments/137_round4_test/r4_tables.py",
          "experiments/137_round4_test/r4_stats.py", "experiments/137_round4_test/r4_sentences.py",
          "experiments/137_round4_test/r4_analyse.py", "experiments/137_round4_test/r4_conclude.py",
          "experiments/137_round4_test/config_round4.json")


def refusal(func, *a):
    """The message with which a start is refused; an error if it is not refused."""
    try:
        func(*a)
    except SystemExit as e:
        return str(e)
    raise AssertionError(f"a start that had to be refused went on: {a}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--scratch", required=True)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--orbits", type=int, default=4, help="development orbits of set L in scope (the same number linearly unstable, at most 8)")
    ap.add_argument("--rungs", type=int, default=3)
    a = ap.parse_args(argv)
    scratch = pathlib.Path(a.scratch).resolve()
    if (ROOT / "ROUND4_FREEZE_MANIFEST.txt").exists():
        raise SystemExit("REFUSED: ROUND4_FREEZE_MANIFEST.txt exists in the campaign folder. This trial belongs to the time before "
                         "the round-4 freeze: it replaces the manifest, the logbook, the served list and the list of frozen files "
                         "of r4_lib inside its own process. Nothing was run.")
    if ROOT.resolve() == scratch or ROOT.resolve() in scratch.parents:
        raise SystemExit("REFUSED: the scratch folder must lie outside the campaign folder")
    if (scratch / "test_run").exists():
        raise SystemExit(f"REFUSED: {scratch / 'test_run'} exists; give an empty scratch folder")
    scratch.mkdir(parents=True, exist_ok=True)
    t_start = time.time()
    logbook_sha_before = RL.sha256(ROOT / "LOGBOOK.md")
    manifest_in_campaign_before = (ROOT / "ROUND4_FREEZE_MANIFEST.txt").exists()
    test_run_in_campaign_before = RL.TEST_ROOT.exists()

    # ---- the scratch copies; the paths of r4_lib are pointed at them inside this process ------
    shutil.copyfile(ROOT / "LOGBOOK.md", scratch / "LOGBOOK.md")
    RL.TEST_ROOT = scratch / "test_run"
    RL.MANIFEST = scratch / "ROUND4_FREEZE_MANIFEST.txt"
    RL.LOGBOOK = scratch / "LOGBOOK.md"
    RL.FREEZE_FILES = LISTED
    root = RL.TEST_ROOT
    steps = []

    def note(what, outcome, text=""):
        steps.append({"step": len(steps) + 1, "what": what, "outcome": outcome, "text": str(text)[:400]})
        print(f"[{len(steps):2d}] {what}: {outcome}" + (f" | {str(text)[:150]}" if text else ""), flush=True)

    # ---- a made-ready test config with one set, K, on a made-up served list ------------------
    cfg = json.loads((HERE / "config_round4.json").read_text())
    for name in ("N1", "N2", "N3"):
        cfg["sets"][name]["t3"].update(band=0.05, words_ahead_and_behind_withdrawn=False)
    cfg["sets"]["N1"]["gate"].update(met=True)
    # made-up figures in the places that a test run refuses as null (simulations S1, S2, S5; the fixed readings)
    cfg["simulation_figures"].update({"S1": {"by_quota": {"64": {"sd": 0.05, "p_lo": None, "p_hi": None}}}, "S2": {"clause": "made-up clause (trial)"},
                                      "S5": {"clause_K": None, "clause_C": None, "no_figure_by_the_rule_of_row_S5": {"K": 0.05, "C": 0.9}}})
    cfg["fixed_readings"].update({"one_radius_from_all_development_families": 0.01})
    cfg["out_root"] = str(root)
    cfg["order_of_sets"] = ["K"]
    cfg["sets"] = {"K": cfg["sets"]["K"]}
    n = max(1, min(int(a.orbits), 8))
    cfg["sets"]["K"]["quota"] = {"deciding": n, "linearly_unstable": n}
    cfg["sets"]["K"]["search_limits"] = {"linearly_unstable": 400}
    cfg["sets"]["K"]["ladder"]["rho_ladder"] = cfg["sets"]["K"]["ladder"]["rho_ladder"][:max(2, int(a.rungs))]
    cfg_file = scratch / "config_trial_of_the_test_path.json"
    cfg_file.write_text(json.dumps(cfg, indent=1) + "\n")
    # The manifest fixes the one config of a test run by its path (r4_lib.TEST_CONFIG). In this trial that config is
    # the file above, in the scratch folder; the made-up manifest lists it under its full path.
    RL.TEST_CONFIG = RL.rel(cfg_file)
    listed = LISTED + (RL.TEST_CONFIG,)
    RL.FREEZE_FILES = listed

    sel3 = RL.read_json(R3_L / "selection.json")["entries"]
    scope = [e["id"] for e in sel3 if e["selected"] and e.get("group") == "in_scope"][:n]
    unst = [e["id"] for e in sel3 if e["selected"] and e.get("group") in ("unstable", "linearly_unstable")][:n]
    ids = [i for pair in zip(unst, scope) for i in pair]
    if len(ids) != 2 * n:
        raise SystemExit(f"the stored selection of set L does not hold {n} orbits of each kind: {len(scope)} in scope, {len(unst)} linearly unstable")
    prep = {r["id"]: r for r in RL.read_jsonl(R3_L / "prep.jsonl")}
    _, prows = RL.read_csv_rows(R3_L / "predictions.csv")
    given = {r["orbit_id"]: {"beta": float(r["beta"]), "q_m3_over_m2": float(r["q"]), "eccentricity": float(r["e"])} for r in prows}

    def served(ctx):
        cands = [{"id": "made-up-0", "draw_index": 0, "closure_state": "not_built"},
                 {"id": "made-up-1", "draw_index": 1, "closure_state": "not_closed", "period": 6.0}]
        rows = {}
        for i in ids:
            cands.append({"id": i, "draw_index": len(cands), "closure_state": "closed_as_generated", "period": prep[i]["work"]["period"]})
            rows[i] = {"record": dict(prep[i]["work"], given=given[i]), "closed_by_preparation": False,
                       "closure_generated": prep[i]["refine"]["closure_used"]}
        return cands, rows, {"source": "made-up served list of development orbits (round-3 test set L)"}

    RUN.served_list = served

    def run(stage, *more, per_set=True):
        return RUN.main(["--config", str(cfg_file), "--stage", stage, "--workers", str(a.workers)] + (["--set", "K"] if per_set else []) + list(more))

    # ---- guard 1: the freeze -----------------------------------------------------------------
    msg = refusal(run, "predict", "--manifest-sha256", "1" * 64)
    assert "does not exist" in msg, msg
    note("stage predict, no manifest", "refused", msg)
    RL.MANIFEST.write_text("".join(f"{RL.sha256(ROOT / f)}  {f}\n" for f in listed))
    msha = RL.sha256(RL.MANIFEST)
    assert not RL.stands_in_logbook(msha)
    msg = refusal(run, "predict", "--manifest-sha256", msha)
    assert "does not stand in LOGBOOK.md" in msg, msg
    note("stage predict, the SHA-256 of the manifest is not in the copy of the logbook", "refused", msg)
    with open(RL.LOGBOOK, "a") as f:
        f.write(f"\n[scratch copy; trial of the test path on development orbits] made-up manifest {msha}\n")
    msg = refusal(run, "predict")
    assert "no --manifest-sha256 was given" in msg, msg
    note("stage predict, no --manifest-sha256", "refused", msg)
    msg = refusal(run, "predict", "--manifest-sha256", "2" * 64)
    assert "does not have the SHA-256 given" in msg, msg
    note("stage predict, another SHA-256 than that of the manifest", "refused", msg)
    M = ["--manifest-sha256", msha]
    # another config of phase 'test', with another quota and another ceiling, which the manifest does not list
    other_cfg = json.loads(cfg_file.read_text())
    other_cfg["sets"]["K"]["quota"] = {"deciding": n + 1, "linearly_unstable": 1}
    other_cfg["cost_rule"]["ceiling_cpu_hours"] = 999.0
    other = scratch / "other_test_config_not_on_the_manifest.json"
    other.write_text(json.dumps(other_cfg, indent=1) + "\n")
    msg = refusal(RUN.main, ["--config", str(other), "--stage", "predict", "--set", "K", "--workers", str(a.workers), *M])
    assert "the config in use is not the config that the manifest lists" in msg and not root.exists(), msg
    note("stage predict with another config of phase 'test' than the one that the manifest lists", "refused; nothing was written", msg)

    # ---- stage 1 ------------------------------------------------------------------------------
    assert run("predict", *M) == 0
    out = root / "K"
    sel = RL.read_json(out / "selection.json")
    assert "what_this_is" not in sel and sel["phase"] == "test"
    groups = [e["group"] for e in sel["entries"]]
    assert groups[:2] == ["not_built", "not_closed"], groups
    assert sel["selected_by_role"] == {"linearly_unstable": n, "deciding": n}, sel["selected_by_role"]
    assert {r["id"] for r in RL.read_jsonl(out / "prep.jsonl")} <= set(ids)
    note("stage predict, the manifest holds and stands in the copy of the logbook", "ran",
         f"walked {sel['n_walked']} candidates: {groups}; selected {sel['selected_by_role']}")
    assert run("second_code", *M) == 0 and run("seal", *M) == 0 and run("anchor", *M, per_set=False) == 0
    seal = RL.check_seal(out, "K", cfg, {"entries": RL.manifest_entries()[0]}, in_logbook=False)["seal"]
    anchor = RL.sha256(root / "seals_anchor.json")
    assert RL.read_json(root / "seals_anchor.json")["manifest_sha256"] == msha
    note("stages second_code, seal, anchor", "ran", f"seal {seal}; anchor {anchor}")

    # ---- stage 2: the anchor and the seal must stand in the logbook ---------------------------
    msg = refusal(run, "neighbours", *M)
    assert "needs --anchor" in msg, msg
    note("stage neighbours, no --anchor", "refused", msg)
    msg = refusal(run, "neighbours", *M, "--anchor", anchor)
    assert "SHA-256 of seals_anchor.json does not stand in LOGBOOK.md" in msg, msg
    note("stage neighbours, the SHA-256 of the anchor is not in the copy of the logbook", "refused", msg)
    with open(RL.LOGBOOK, "a") as f:
        f.write(f"[scratch copy] anchor {anchor}\n")
    msg = refusal(run, "neighbours", *M, "--anchor", anchor)
    assert "the seal of set K" in msg and "does not stand in LOGBOOK.md" in msg, msg
    assert not (out / "neighbours.jsonl").exists()
    note("stage neighbours, the seal of the set is not in the copy of the logbook", "refused; no neighbour record exists", msg)
    with open(RL.LOGBOOK, "a") as f:
        f.write(f"[scratch copy] seal of set K {seal}\n")
    t0 = time.time()
    assert run("neighbours", *M, "--anchor", anchor) == 0
    recs = RL.read_jsonl(out / "neighbours.jsonl")
    n_rungs = len(cfg["sets"]["K"]["ladder"]["rho_ladder"])
    assert len(recs) == 2 * n * n_rungs * 32 and not any("reused_from" in r for r in recs) and all(r["status"] != "error" for r in recs)
    note("stage neighbours, the seal and the anchor stand in the copy of the logbook", "ran",
         f"{len(recs)} fresh neighbour runs in {time.time() - t0:.0f} s of wall time with {a.workers} workers")

    # ---- the fresh runs against the stored round-3 records ------------------------------------
    want = {}
    with open(R3_L / "neighbours.jsonl") as fh:
        for line in fh:
            r = json.loads(line)
            if r["rho_index"] < n_rungs and r["orbit"] in ids:
                want[r["id"]] = r
    equal = sum(1 for r in recs if r["id"] in want and W.without_timing(r) == W.without_timing(want[r["id"]]))
    text_equal = sum(1 for r in recs if r["id"] in want
                     and json.dumps(W.without_timing(r), sort_keys=True) == json.dumps(W.without_timing(want[r["id"]]), sort_keys=True))
    differ = [r["id"] for r in recs if r["id"] not in want or W.without_timing(r) != W.without_timing(want[r["id"]])]
    cpu_fresh = sum(float(r.get("cpu_total") or 0.0) for r in recs)
    note("fresh neighbour runs against the stored round-3 records of the same orbit, rung and draw, outside the timing fields",
         f"{equal} of {len(recs)} equal", f"as JSON text with sorted keys: {text_equal} of {len(recs)}; differ: {differ[:5]}")
    assert equal == len(recs) == text_equal

    # ---- re-check and tables ------------------------------------------------------------------
    msg = refusal(run, "tables", *M, "--anchor", anchor)
    assert "is started only after" in msg, msg
    note("stage tables before the re-check", "refused", msg)
    assert run("recheck", *M, "--anchor", anchor) == 0 and run("tables", *M, "--anchor", anchor) == 0
    _, rows = RL.read_csv_rows(out / "orbit_table.csv")
    assert [r["complete"] for r in rows] == ["1"] * (2 * n)
    assert "what_this_is" not in RL.read_json(out / "tables_meta.json")
    note("stages recheck and tables", "ran", f"{len(rows)} orbits, all complete; {len(RL.read_jsonl(out / 'recheck_tol.jsonl'))} re-check runs")

    # ---- after a start: the manifest or a listed file changes ---------------------------------
    kept = RL.MANIFEST.read_text()
    RL.MANIFEST.write_text(kept + "\n")
    msg = refusal(run, "tables", *M, "--anchor", anchor)
    assert "does not have the SHA-256 given" in msg, msg
    note("stage tables, the manifest changed after the start", "refused", msg)
    RL.MANIFEST.write_text("".join(f"{'9' * 64 if f == RL.RULE_TEXT else RL.sha256(ROOT / f)}  {f}\n" for f in listed))
    msg = refusal(run, "tables", "--manifest-sha256", RL.sha256(RL.MANIFEST), "--anchor", anchor)
    assert "differ from the manifest" in msg, msg
    note("stage tables, a rule file does not have the SHA-256 of the manifest", "refused", msg)
    RL.MANIFEST.write_text(kept)

    # ---- nothing of the campaign changed ------------------------------------------------------
    logbook_sha_after = RL.sha256(ROOT / "LOGBOOK.md")
    real = (ROOT / "LOGBOOK.md").read_text()
    in_real = [name for name, sha in (("manifest", msha), ("anchor", anchor), ("seal", seal)) if sha in real]
    assert not in_real, f"a checksum of the trial stands in the logbook of the campaign: {in_real}"
    copy_lines = RL.LOGBOOK.read_text().splitlines()
    assert sum(1 for ln in copy_lines if ln.startswith("[scratch copy")) == 3
    note("the logbook of the campaign", "not written by the trial",
         "none of the three checksums of the trial stands in it; its SHA-256 before and after the trial "
         + ("is the same" if logbook_sha_after == logbook_sha_before else "differs: another task wrote to it while the trial ran"))
    assert (ROOT / "ROUND4_FREEZE_MANIFEST.txt").exists() == manifest_in_campaign_before
    assert (ROOT / "results" / "137_round4_test" / "test_run").exists() == test_run_in_campaign_before
    r4_ids = [r["id"] for r in recs if RL.is_r4_id(r["orbit"])]
    assert not r4_ids
    record = {
        "what_this_is": RL.REHEARSAL_WORDS,
        "status": "REHEARSAL ON DEVELOPMENT ORBITS: a trial of the path of a test run (phase 'test') with a made-up manifest, a scratch "
                  "copy of LOGBOOK.md and a made-up served list of development orbits of the round-3 test set L. Nothing here is a test result.",
        "script": "experiments/137_round4_test/rehearse_guards.py",
        "scratch_folder": str(scratch),
        "logbook_of_the_campaign_sha256_before_and_after": [logbook_sha_before, logbook_sha_after],
        "logbook_of_the_campaign_changed_while_the_trial_ran": logbook_sha_after != logbook_sha_before,
        "checksums_of_the_trial_that_stand_in_the_logbook_of_the_campaign": 0,
        "lines_appended_to_the_scratch_copy_of_the_logbook": 3,
        "freeze_manifest_in_the_campaign_folder": {"before": manifest_in_campaign_before, "after": (ROOT / "ROUND4_FREEZE_MANIFEST.txt").exists()},
        "made_up_manifest": {"sha256": msha, "files_listed": list(listed)},
        "development_orbits": ids, "candidates_without_a_record": ["made-up-0 (not built)", "made-up-1 (not closed)"],
        "ladder": cfg["sets"]["K"]["ladder"]["rho_ladder"],
        "seal": seal, "anchor_sha256": anchor,
        "fresh_neighbour_runs": len(recs), "equal_to_the_stored_round3_record_outside_the_timing_fields": equal,
        "equal_as_json_text_with_sorted_keys": text_equal, "cpu_seconds_fresh_runs": cpu_fresh,
        "ids_of_a_round4_list_in_the_run": 0,
        "steps": steps, "wall_seconds": time.time() - t_start, "written": RL.utc_now(),
        "code_sha256": {f: RL.sha256(ROOT / f) for f in LISTED},
    }
    RECORD.parent.mkdir(parents=True, exist_ok=True)
    RECORD.write_text(json.dumps(record, indent=1) + "\n")
    print(f"trial of the test path: {len(steps)} steps, {sum(1 for s in steps if s['outcome'].startswith('refused'))} refusals shown, "
          f"{equal} of {len(recs)} fresh neighbour runs equal to the stored records; record: {RECORD.relative_to(ROOT)}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
