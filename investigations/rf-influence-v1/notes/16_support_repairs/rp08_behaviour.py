"""DEVELOPMENT PHASE (26 December 2026). Support script of notes/16_prefreeze_repairs.md.

The repaired behaviours, run and watched on DEVELOPMENT orbits in a throw-away clone of the
campaign folder (rp01_make_scratch_root.sh). Nothing is written into the campaign folder. No
manifest file is written anywhere: for part E the function r3_lib.check_freeze of the CLONE is
replaced in memory by one that returns a made-up answer, and the config used there holds
development sets only, so the second lock (r3_lib.refuse_unfrozen, untouched) still refuses every
test orbit. No orbit id is printed.

    usage: .env/bin/python -B rp08_behaviour.py <clone> [A B C D E]

Parts
  A  through main() with the rehearsal config (out_root changed), set dev_R4 from empty folders:
     stage 1 twice; a changed prediction row; neighbour runs; tables; analysis; a changed
     predictions.csv, a changed preparation row, a changed orbit table; one missing neighbour.
  B  a prediction job whose worker process dies twice (review finding code-3).
  C  the second measurement when one orbit has an incomplete main run (code-2).
  D  an orbit of the opened family whose computed label is missing (leakage-6).
  E  the rules of a test run through main(), with a made-up answer of check_freeze (leakage-15,
     leakage-16, code-4, statistics-11).
  F  the mark of a candidate named under data/ (leakage-7), and a prediction that fails in
     stage 1, from the count of stage 1 to the 5 % rule of the analysis (statistics-10).
"""
from __future__ import annotations

import copy
import hashlib
import io
import json
import os
import pathlib
import shutil
import sys

sys.dont_write_bytecode = True
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
assert not os.environ.get("RFI_UNSEAL_LOCKBOX")

KILL_HELPER = '''"""Scratch helper of rp08_behaviour.py: a prediction worker that ends its own process for one orbit."""
import os


def predict_or_die(item):
    if os.environ.get("RP08_KILL_ID") == item["id"]:
        os._exit(3)
    import r3_predict
    return r3_predict.predict_orbit(item)
'''

FAIL_HELPER = '''"""Scratch helper of rp08_behaviour.py: a prediction worker that reports an error for one orbit."""
import os


def predict_or_error(item):
    if os.environ.get("RP08_FAIL_ID") == item["id"]:
        return {"id": item["id"], "set": item["set"], "orbit_id": item["id"], "status": "error", "error": "made up by rp08_behaviour.py", "cpu_predict": 0.0}
    import r3_predict
    return r3_predict.predict_orbit(item)
'''

OUT = []


def say(tag, ok, text):
    line = f"{tag:4s} {'as claimed' if ok else 'NOT AS CLAIMED'} | {text}"
    OUT.append(line)
    print(line, flush=True)


def call(fn, *a, **k):
    """(return value or None, text of the SystemExit or None, printed text)."""
    buf, old = io.StringIO(), sys.stdout
    sys.stdout = buf
    try:
        return fn(*a, **k), None, buf.getvalue()
    except SystemExit as e:
        return None, str(e), buf.getvalue()
    finally:
        sys.stdout = old


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def rows(p):
    return [json.loads(x) for x in pathlib.Path(p).read_text().splitlines() if x.strip()]


def write_rows(p, rr):
    pathlib.Path(p).write_text("".join(json.dumps(r) + "\n" for r in rr))


def main():
    clone = pathlib.Path(sys.argv[1]).resolve()
    parts = set(sys.argv[2:]) or set("ABCDEF")
    assert not (clone / "ROUND3_FREEZE_MANIFEST.txt").exists() and "scratchpad" in str(clone)
    E = clone / "experiments" / "110_round3_test"
    sys.path.insert(0, str(E))
    import r3_lib as RL
    import r3_run as RUN
    import r3_tables as T
    import r3_workers as W
    import r3_predict as P
    import r3_analyse as AN
    assert RL.ROOT == clone and not RL.MANIFEST.exists()
    cfg0 = json.loads((E / "config_rehearsal.json").read_text())
    REH = clone / "results/110_round3_test/rehearsal_dev_v3"
    work = clone / "rp08"
    work.mkdir(exist_ok=True)
    fixed3 = ("predictions.csv", "selection.json", "predictions.sha256")

    def config(name, out_root, **over):
        c = copy.deepcopy(cfg0)
        c.update(out_root=out_root, **over)
        f = work / f"{name}.json"
        f.write_text(json.dumps(c, indent=1) + "\n")
        return c, f

    # ------------------------------------------------------------------------------------- A
    if "A" in parts:
        cfg, cf = config("cfg_a", "results/110_round3_test/trial_a")
        out = clone / "results/110_round3_test/trial_a/dev_R4"
        shutil.rmtree(out.parent, ignore_errors=True)
        base = ["--config", str(cf), "--set", "dev_R4", "--workers", "2"]
        r, err, txt = call(RUN.main, base + ["--stage", "predict"])
        seal1 = RL.check_predictions_fixed(out)["seal"]
        cols = (out / "predictions.csv").read_text().splitlines()[0].split(",")
        say("A1", r == 0 and {"NN", "NN_grid_steps", "NN_band"} <= set(cols) and "SEAL of set dev_R4" in txt,
            "stage 1 through main() from an empty folder: predictions.csv, selection.json, predictions.sha256 (three lines and the seal) written; "
            f"the columns NN, NN_grid_steps, NN_band are in predictions.csv; seal printed")
        before = {f: (out / f).read_bytes() for f in fixed3}
        r, err, txt = call(RUN.main, base + ["--stage", "predict"])
        say("A2", r == 0 and "nothing was rewritten" in txt and {f: (out / f).read_bytes() for f in fixed3} == before,
            "stage 1 started again with unchanged rows: 'nothing was rewritten', the three files keep their bytes (also their times of writing)")
        good = (out / "predict.jsonl").read_text()
        rr = rows(out / "predict.jsonl")
        rr[0]["P"] = 2.0 * rr[0]["P"]
        write_rows(out / "predict.jsonl", rr)
        r, err, txt = call(RUN.main, base + ["--stage", "predict"])
        starts, ends = [s["stage"] for s in rows(out / "stage_starts.jsonl")], [s["stage"] for s in rows(out / "stages.jsonl")]
        say("A3", err is not None and "REFUSED" in err and "never replaced" in err and {f: (out / f).read_bytes() for f in fixed3} == before,
            "one predicted radius doubled in predict.jsonl, stage 1 started again: REFUSED, nothing written (leakage-1, code-4)")
        say("A3b", starts == ["predict"] * 3 and ends == ["predict"] * 2,
            f"the refused start left a line in stage_starts.jsonl and none in stages.jsonl: starts {starts}, ends {ends} (code-11)")
        (out / "predict.jsonl").write_text(good)
        r, err, txt = call(RUN.main, base + ["--stage", "neighbours"])
        n_main = len(rows(out / "neighbours.jsonl"))
        r2, err2, _ = call(RUN.main, base + ["--stage", "recheck"])
        r3, err3, _ = call(RUN.main, base + ["--stage", "tables"])
        r4, err4, _ = call(RUN.main, base + ["--stage", "analyse"])
        rep = out / "analysis" / "r3_analysis_C2.json"
        say("A4", r == 0 and r2 == 0 and r3 == 0 and r4 == 0 and n_main == 72 and rep.exists(),
            f"neighbours ({n_main} records), recheck, tables, analyse through main(): all returned 0; report written")
        twin = REH / "dev_R4"
        same = all(sha(out / f) == sha(twin / f) for f in ("predictions.csv", "selection.json", "orbit_table.csv", "share_curves.csv"))
        say("A5", same and seal1 == RL.check_predictions_fixed(twin)["seal"],
            "this run from empty folders gives the bytes of the rehearsal on record for predictions, selection, orbit table and share curves, and the same seal")
        inputs = json.loads(rep.read_text())["inputs"]
        say("A6", inputs.get("seal") == seal1 and inputs["orbit_table_against_predictions"]["equal"] is True,
            f"the report carries the seal and the comparison of the orbit table with predictions.csv (columns {inputs['orbit_table_against_predictions']['columns_compared']})")
        # a changed orbit table
        import pandas as pd
        tgood = (out / "orbit_table.csv").read_bytes()
        t = pd.read_csv(out / "orbit_table.csv")
        t.loc[0, "P"] = 2.0 * t.loc[0, "P"]
        t.to_csv(out / "orbit_table.csv", index=False, float_format="%.17g")
        rep_time = rep.stat().st_mtime_ns
        r, err, txt = call(RUN.main, base + ["--stage", "analyse"])
        info = rows(out / "stages.jsonl")[-1]["info"]
        say("A7", rep.stat().st_mtime_ns == rep_time and info.get("returncode") not in (0, None),
            f"P of one row doubled in orbit_table.csv, stage analyse: the analysis refused (return code {info.get('returncode')} of r3_analyse.py), the report was not rewritten")
        say("A7b", r != 0,
            f"... and r3_run.py --stage analyse itself reports the refusal through its own return value (it returned {r!r}, SystemExit {err!r})")
        meta_good = (out / "tables_meta.json").read_text()
        meta = json.loads(meta_good)
        meta["sha256"]["orbit_table.csv"] = sha(out / "orbit_table.csv")
        (out / "tables_meta.json").write_text(json.dumps(meta, indent=1) + "\n")
        r, err, _ = call(AN.main, ["--config", str(cf), "--set", "dev_R4"])
        say("A8", err is not None and "differ from predictions.csv" in err,
            "the same changed table with its checksum in tables_meta.json brought into line: the analysis still refuses, by comparing the columns with predictions.csv")
        (out / "orbit_table.csv").write_bytes(tgood)
        (out / "tables_meta.json").write_text(meta_good)
        # a changed predictions.csv, a changed preparation row
        pgood = (out / "predictions.csv").read_text()
        (out / "predictions.csv").write_text(pgood.replace("dev_R4", "dev_R4 ", 1))
        r, err, _ = call(RUN.main, base + ["--stage", "tables"])
        r_n, err_n, _ = call(RUN.main, base + ["--stage", "neighbours"])
        say("A9", err is not None and "REFUSED" in err and err_n is not None and "REFUSED" in err_n,
            "one character of predictions.csv changed: the tables stage and the neighbour stage refuse")
        (out / "predictions.csv").write_text(pgood)
        prep_good = (out / "prep.jsonl").read_text()
        pr = rows(out / "prep.jsonl")
        sel_ids = [e["id"] for e in json.loads((out / "selection.json").read_text())["entries"] if e["selected"]]
        for x in pr:
            if x["id"] == sel_ids[0]:
                x["orb"]["ell"] = x["orb"]["ell"] * (1 + 1e-12)
        write_rows(out / "prep.jsonl", pr)
        r, err, _ = call(RUN.main, base + ["--stage", "tables"])
        say("A10", err is not None and "preparation rows" in err,
            "the scale ell of one selected orbit changed by a relative 1e-12 in prep.jsonl: the tables stage refuses (the checksum of the preparation rows)")
        (out / "prep.jsonl").write_text(prep_good)
        # one missing neighbour (code-1)
        nb_good = (out / "neighbours.jsonl").read_text()
        nr = rows(out / "neighbours.jsonl")
        write_rows(out / "neighbours.jsonl", nr[1:])
        r, err, _ = call(RUN.main, base + ["--stage", "tables"])
        tab = pd.read_csv(out / "orbit_table.csv")
        r, err, _ = call(AN.main, ["--config", str(cf), "--set", "dev_R4"])
        cnt = json.loads(rep.read_text())["counts"]
        say("A11", int(tab["complete"].sum()) == len(tab) - 1 and cnt["technical_failures_all"] == 1,
            f"one of {len(nr)} neighbour records removed (a rung with 3 of 4): the table marks the orbit not complete and writes no share; the analysis counts "
            f"{cnt['technical_failures_all']} technical failure and scores {cnt['in_scope_scored']} of {cnt['in_scope']} in-scope orbits (code-1)")
        (out / "neighbours.jsonl").write_text(nb_good)
        call(RUN.main, base + ["--stage", "tables"])

    # ------------------------------------------------------------------------------------- B
    if "B" in parts:
        (E / "rp08_kill.py").write_text(KILL_HELPER)
        import rp08_kill
        cfg, cf = config("cfg_b", "results/110_round3_test/trial_b")
        out = clone / "results/110_round3_test/trial_b/dev_R4"
        shutil.rmtree(out.parent, ignore_errors=True)
        out.mkdir(parents=True)
        for f in ("labels.jsonl", "prep.jsonl"):
            shutil.copyfile(REH / "dev_R4" / f, out / f)
        ctx = {"cfg": cfg, "sc": cfg["sets"]["dev_R4"], "out": out, "name": "dev_R4", "workers": 1, "frozen": RL.frozen_config(cfg)}
        ids = cfg["sets"]["dev_R4"]["orbit_ids"]
        real = W.predict_work
        W.predict_work = rp08_kill.predict_or_die
        os.environ["RP08_KILL_ID"] = ids[-1]
        r, err, txt = call(RUN.stage_predict, ctx)
        wrote = sorted(p.name for p in out.iterdir())
        say("B1", err is not None and "STOPPED" in err and "lost" in err and not any(f in wrote for f in fixed3),
            f"the worker process of one prediction job ends itself on both attempts: stage 1 STOPPED ({err.split('.')[0] if err else None}); no selection, no predictions, no checksum file "
            f"(files in the folder: {wrote}) (code-3)")
        W.predict_work = real
        os.environ.pop("RP08_KILL_ID")
        r, err, txt = call(RUN.stage_predict, ctx)
        ok = err is None and RL.check_predictions_fixed(out)["seal"] == RL.check_predictions_fixed(REH / "dev_R4")["seal"]
        say("B2", ok, "the same command started again finishes stage 1; the seal is that of the rehearsal on record (stored labels and preparation rows, predictions computed now)")
        (E / "rp08_kill.py").unlink()

    # ------------------------------------------------------------------------------------- C
    if "C" in parts:
        cfg, cf = config("cfg_c", "results/110_round3_test/trial_c")
        out = clone / "results/110_round3_test/trial_c/dev_U"
        shutil.rmtree(out.parent, ignore_errors=True)
        shutil.copytree(REH / "dev_U", out)
        ctx = {"cfg": cfg, "cfg_path": cf, "sc": cfg["sets"]["dev_U"], "out": out, "name": "dev_U", "workers": 1, "frozen": RL.frozen_config(cfg)}
        sel = [e for e in json.loads((out / "selection.json").read_text())["entries"] if e["selected"]]
        chosen = [e["id"] for e in sel if e.get("second_measurement")]
        nr = rows(out / "neighbours.jsonl")
        drop = next(i for i, x in enumerate(nr) if x["orbit"] == chosen[0])
        write_rows(out / "neighbours.jsonl", [x for i, x in enumerate(nr) if i != drop])
        r, err, txt = call(RUN.stage_neighbours, ctx, "long")
        say("C1", err is not None and "second_plan.json" in err and "differs" in err,
            "one main record of the earlier of the two orbits removed, plan on file kept: the second measurement refuses to replace the plan")
        (out / "second_plan.json").unlink()
        long_all = rows(out / "neighbours_long.jsonl")
        r, err, txt = call(RUN.stage_neighbours, ctx, "long")
        plan = json.loads((out / "second_plan.json").read_text())
        left = plan.get("left_out_main_runs_incomplete") or []
        say("C2", err is None and list(plan["orbits"]) == chosen[1:] and len(left) == 1 and r["jobs"] == sum(1 for x in long_all if x["orbit"] == chosen[1]) and r["ran_now"] == 0,
            f"plan computed anew: the orbit is left out and named (position {left[0]['position_among_the_chosen_orbits'] if left else None}, {left[0]['main_records_found'] if left else None} of "
            f"{left[0]['main_records_planned'] if left else None} main records), the other orbit keeps its {r['jobs'] if r else None} long runs (all on file, none run again) (code-2)")
        tab, meta = T.write_tables(out)
        r, err, _ = call(AN.main, ["--config", str(cf), "--set", "dev_U"])
        rep = json.loads((out / "analysis" / "r3_analysis_U.json").read_text())
        say("C3", meta["second_measurement_orbits_left_out_main_runs_incomplete"] == 1 and rep["counts"]["technical_failures_all"] == 1 and rep["second_measurement"]["in_scope_orbits_with_a_long_curve"] == 1,
            f"tables and analysis: 1 orbit left out of the second measurement, {rep['counts']['technical_failures_all']} technical failure, "
            f"{rep['second_measurement']['in_scope_orbits_with_a_long_curve']} orbit with a curve at the long horizon ({rep['second_measurement']['orbits_scored']} scored); the orbit left out is not scored")

    # ------------------------------------------------------------------------------------- D
    if "D" in parts:
        cfg = cfg0
        sc = cfg["sets"]["dev_opened"]
        prep = rows(REH / "dev_opened" / "prep.jsonl")
        pred = {r["id"]: r for r in rows(REH / "dev_opened" / "predict.jsonl")}
        p = next(x for x in prep if pred[x["id"]].get("linearly_stable") == 1)
        assert RL.refuse_unfrozen([p["id"]]) == 0
        broken = dict(p, label_direct={"verdict": "error", "error": "made up: the labeller raised"})
        item = {"id": p["id"], "set": "dev_opened", "prep": broken, "stored_label": {"verdict": "stable", "margin": 0.01}, "stored_is_verdict": False,
                "n_periods": 2000, "mid": 1000, "long": None, "lin_seed_index": 0, "scope": cfg["scope"], "numbers": {}, "level_shift": None, "extra": {}}
        row = P.predict_orbit(item)
        say("D1", row["status"] == "ok" and row["verdict"] is None and row["prediction_kind"] == "abstain" and row["in_scope"] == 0 and RUN.group_of(row, broken) == "undecided"
            and row.get("verdict_stored") == "stable",
            f"a linearly stable development orbit of the opened family whose computed label is missing, the stored label (linearly stable) carried beside: verdict {row['verdict']}, "
            f"prediction '{row['prediction_kind']}', group '{RUN.group_of(row, broken)}' (leakage-6)")
        v_old = P.verdict_of(broken, {"verdict": "stable"}, True)
        say("D2", v_old[0] == "stable", "only with label_source = stored_opened_family (not used by any set of the test config) does the stored label stand in")

    # ------------------------------------------------------------------------------------- E
    if "E" in parts:
        cfg, cf = config("cfg_e", "results/110_round3_test/trial_e", phase="test")
        root = clone / "results/110_round3_test/trial_e"
        shutil.rmtree(root, ignore_errors=True)
        shutil.copytree(REH, root, ignore=shutil.ignore_patterns("*.log", "rehearsal_check.json"))
        made_up = {"value": "m" * 64}
        real_check = RL.check_freeze

        def fake_check(c):
            if c["phase"] != RL.PHASE_TEST:
                return real_check(c)
            return {"phase": RL.PHASE_TEST, "manifest": "made-up answer of rp08_behaviour.py; no manifest file exists", "manifest_sha256": made_up["value"], "n_files": 0}
        r, err, _ = call(RUN.main, ["--config", str(cf), "--set", "dev_H", "--stage", "tables", "--workers", "1", "--seal", "0" * 64])
        say("E0", err is not None and "does not exist" in err, "before anything is replaced: a config of phase 'test' is refused, no manifest exists in the clone")
        RL.check_freeze = fake_check
        cfg_sha = RL.sha256(cf)
        for d in root.iterdir():
            if (d / "config_used.json").exists():
                u = json.loads((d / "config_used.json").read_text())
                u.update(config_sha256=cfg_sha, freeze=fake_check(cfg), phase="test")
                (d / "config_used.json").write_text(json.dumps(u, indent=1) + "\n")
        seal = RL.check_predictions_fixed(root / "dev_H")["seal"]
        base = ["--config", str(cf), "--set", "dev_H", "--workers", "1"]
        r, err, _ = call(RUN.main, base + ["--stage", "all"])
        say("E1", err is not None and "--stage all is not allowed" in err, "main(), phase 'test': --stage all REFUSED (leakage-15)")
        got = {}
        for st in ("neighbours", "second", "recheck", "tables", "analyse"):
            r, err, _ = call(RUN.main, base + ["--stage", st])
            got[st] = bool(err and "--seal" in err)
        say("E2", all(got.values()), f"main(), phase 'test': every later stage without --seal REFUSED {got} (code-4)")
        r, err, _ = call(RUN.main, base + ["--stage", "predict"])
        r2, err2, _ = call(RUN.main, base + ["--stage", "predict", "--manifest-sha256", "f" * 64])
        say("E3", bool(err and "--manifest-sha256" in err) and bool(err2 and "does not have the SHA-256 given" in err2),
            "main(), phase 'test': stage predict without --manifest-sha256 REFUSED; with a value that is not the checksum of the manifest REFUSED (leakage-16)")
        r, err, _ = call(RUN.main, base + ["--stage", "predict", "--manifest-sha256", "M" * 64])
        say("E3b", bool(err and "development set in a config of phase 'test'" in err),
            "with the right value stage predict goes on to the list and stops there: a development set is refused in a config of phase 'test' (so stage 1 of a test run cannot be rehearsed this way)")
        r, err, _ = call(RUN.main, base + ["--stage", "neighbours", "--seal", "0" * 64])
        say("E4", bool(err and "seal given (--seal) is not the seal" in err), "main(), phase 'test': neighbour stage with a wrong seal REFUSED")
        r, err, txt = call(RUN.main, base + ["--stage", "neighbours", "--seal", seal.upper()])
        say("E5", r == 0 and err is None, "with the right seal (upper case accepted) and the predictions of all six rehearsal sets fixed, the neighbour stage runs (all records on file; nothing run again)")
        keep = (root / "dev_L" / "predictions.sha256").read_text()
        (root / "dev_L" / "predictions.sha256").unlink()
        r, err, _ = call(RUN.main, base + ["--stage", "neighbours", "--seal", seal])
        say("E6", bool(err and "no predictions.sha256 yet for the sets ['dev_L']" in err), "one other set without predictions.sha256: the neighbour stage of dev_H REFUSED (leakage-15)")
        (root / "dev_L" / "predictions.sha256").write_text(keep)
        sel_l = (root / "dev_L" / "selection.json").read_text()
        (root / "dev_L" / "selection.json").write_text(sel_l.replace("dev_L", "dev_l", 1))
        r, err, _ = call(RUN.main, base + ["--stage", "neighbours", "--seal", seal])
        say("E6b", bool(err and "REFUSED" in err and "selection.json" in err), "one other set whose selection.json no longer carries its checksum: the neighbour stage of dev_H REFUSED")
        (root / "dev_L" / "selection.json").write_text(sel_l)
        r, err, _ = call(RUN.main, base + ["--stage", "tables", "--seal", "1" * 64])
        r2, err2, _ = call(RUN.main, base + ["--stage", "tables", "--seal", seal])
        say("E7", bool(err and "seal given" in err) and r2 == 0, "tables stage: wrong seal REFUSED, right seal runs")
        made_up["value"] = "n" * 64
        r, err, _ = call(RUN.main, base + ["--stage", "tables", "--seal", seal])
        say("E8", bool(err and "another freeze manifest" in err), "the manifest answer changes between two stages of a set: REFUSED (leakage-16)")
        made_up["value"] = "m" * 64
        r, err, _ = call(AN.main, ["--config", str(cf), "--set", "dev_H"])
        r2, err2, _ = call(AN.main, ["--config", str(cf), "--set", "dev_H", "--seal", "2" * 64])
        say("E9", bool(err and "needs --seal" in err) and bool(err2 and "seal given" in err2), "r3_analyse.py, phase 'test': without --seal REFUSED; with a wrong seal REFUSED")
        r, err, _ = call(RUN.main, base + ["--stage", "analyse", "--seal", seal])
        repf = root / "dev_H" / "analysis" / "r3_analysis_H.json"
        rep = json.loads(repf.read_text())
        say("E10", r == 0 and rep["inputs"]["seal"] == seal and rep["inputs"]["seal_given_on_the_command_line"] is True and rep["inputs"]["freeze"]["manifest_sha256"] == "m" * 64
            and rep["inputs"]["phase"] == "test" and not rep.get("development_rehearsal"),
            f"stage analyse through main() with the seal: report written with seal, manifest checksum and phase 'test' (verdict printed for the 5 in-scope development orbits: {rep['verdict']['set']})")
        say("E11", True, "NOTE: r3_analyse.py itself never asked whether a manifest exists or holds (no manifest file exists in the clone); in a test run only r3_run.py asks")
        r, err, txt = call(AN.main, ["--config", str(cf), "--conclude"])
        con = json.loads((root / "r3_conclusion.json").read_text()) if (root / "r3_conclusion.json").exists() else {}
        say("E12", r == 0 and con.get("pattern") == "incomplete",
            f"--conclude with phase 'test' and no report named A ... U: pattern '{con.get('pattern')}' (the rehearsal sets carry other names); it ran without asking for the manifest")
        RL.check_freeze = real_check
        r, err, _ = call(RUN.main, base + ["--stage", "tables", "--seal", seal])
        say("E13", bool(err and "does not exist" in err), "check_freeze put back: the same command is refused again (no manifest)")

    # ------------------------------------------------------------------------------------- F
    if "F" in parts:
        # one stage 1 on the six walked orbits of the rehearsal set dev_H: the prediction of the earliest in-scope orbit reports
        # an error, and the next in-scope orbit carries the mark that only set C2 has in the test config
        (E / "rp08_fail.py").write_text(FAIL_HELPER)
        import rp08_fail
        import pandas as pd
        c = copy.deepcopy(cfg0)
        ent = json.loads((REH / "dev_H" / "selection.json").read_text())["entries"]
        walked = [e["id"] for e in ent]
        ins = [e for e in ent if e["group"] == "in_scope"]
        victim, marked = ins[0]["id"], ins[1]["id"]
        pos = int(ins[1]["lin_seed_index"])
        c["sets"]["dev_H"]["orbit_ids"] = [i for i in c["sets"]["dev_H"]["orbit_ids"] if i in walked]
        c["sets"]["dev_H"]["candidates_named_in_files_under_data"] = {"draw_positions": [pos], "files": ["made up"], "text": "made up by rp08_behaviour.py"}
        c["out_root"] = "results/110_round3_test/trial_f"
        cf = work / "cfg_f.json"
        cf.write_text(json.dumps(c, indent=1) + "\n")
        out = clone / "results/110_round3_test/trial_f/dev_H"
        shutil.rmtree(out.parent, ignore_errors=True)
        out.mkdir(parents=True)
        for f in ("labels.jsonl", "prep.jsonl"):
            shutil.copyfile(REH / "dev_H" / f, out / f)
        ctx = {"cfg": c, "cfg_path": cf, "sc": c["sets"]["dev_H"], "out": out, "name": "dev_H", "workers": 2, "frozen": RL.frozen_config(c)}
        real = W.predict_work
        W.predict_work = rp08_fail.predict_or_error
        os.environ["RP08_FAIL_ID"] = victim
        r, err, _ = call(RUN.stage_predict, ctx)
        W.predict_work = real
        os.environ.pop("RP08_FAIL_ID")
        (E / "rp08_fail.py").unlink()
        selj = json.loads((out / "selection.json").read_text())
        grp = {e["id"]: (e["group"], e["selected"]) for e in selj["entries"]}
        pred = pd.read_csv(out / "predictions.csv")
        named = selj["candidates_named_in_files_under_data"]
        for f in ("neighbours.jsonl", "recheck_tol.jsonl"):
            shutil.copyfile(REH / "dev_H" / f, out / f)
        RL.open_run_folder(out, c, cf, RL.sha256(cf), "dev_H", "rp08_behaviour.py", RL.check_freeze(c))
        T.write_tables(out)
        r2, err2, _ = call(AN.main, ["--config", str(cf), "--set", "dev_H"])
        rep = json.loads((out / "analysis" / "r3_analysis_H.json").read_text())
        md = (out / "analysis" / "r3_analysis_H.md").read_text()
        blk = rep["reported_apart_flags"]["named_under_data"]
        say("F1", err is None and int(pred.set_index("orbit_id").loc[marked, "named_under_data"]) == 1 and int(pred["named_under_data"].sum()) == 1
            and named["of_them_walked"] == [pos] and named["of_them_selected"] == [pos] and blk["orbits_in_the_table"] == 1 and blk["in_scope_scored"] == 1 and bool(blk.get("bars_without_them")),
            f"a rehearsal set given the key of set C2: stage 1 writes the column named_under_data (1 for the marked orbit, 0 for the {len(pred) - 1} others) and the counts into selection.json; "
            f"the analysis lists the orbit apart ({blk['orbits_in_the_table']} orbit, {blk['in_scope_scored']} in scope) with the bar statistics without it "
            f"({ {k: round(v['observed'], 3) for k, v in (blk.get('bars_without_them') or {}).items()} }); the block is in the Markdown report: {'named in a file under data/' in md} (leakage-7)")
        bar = rep["bars"][0]
        say("F2", grp[victim] == ("predict_failed", False) and selj["for_the_sentences"]["predictions_failed_on_a_candidate_not_found_linearly_unstable"] == 1
            and rep["informative"]["predictions_failed_in_stage_1_counted_with_them"] == 1 and bar["met"] is False and "no finite radius" in (bar.get("note") or ""),
            f"the prediction of one linearly stable development orbit reports an error in stage 1: group {grp[victim][0]}, not measured; stage 1 counts 1; the analysis counts it with "
            f"the in-scope orbits without a finite radius (share {rep['informative']['share_in_scope_without_a_finite_radius_of_P']:.2f} = 1 of {rep['counts']['in_scope_scored']} scored + 1) and "
            f"bar H1 counts as not met although the observed value {bar['observed']:.3f} is inside the bar (statistics-10)")
        sc_counts = rep.get("selection_counts", {}).get("for_the_sentences", {})
        say("F3", sc_counts.get("linearly_stable_candidates_examined") == selj["for_the_sentences"]["linearly_stable_candidates_examined"],
            f"the counts of stage 1 reach the report through tables_meta.json: {sc_counts} (leakage-14; the clause itself is appended only to an informative verdict)")

    (work / "out_rp08_behaviour.txt").write_text("\n".join(OUT) + "\n")
    bad = [ln for ln in OUT if "NOT AS CLAIMED" in ln]
    print(f"\n{len(OUT)} checks; not as claimed: {len(bad)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
