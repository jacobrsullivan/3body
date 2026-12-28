"""DEVELOPMENT PHASE (26 December 2026). Support script of notes/16_prefreeze_repairs.md.

Question: for each repair that notes/15_round3_review_response.md calls "repaired", would a test
of the registered test commands fail if the repair were taken out again?

Method. In a throw-away clone of the campaign folder (rp01_make_scratch_root.sh) ONE piece of a
repair is taken out of a COPY of a pipeline file (a "mutation"), the registered tests are run in
the clone, and the copy is restored from the campaign folder. No file of the campaign folder is
written. No manifest exists in the clone, so no test orbit can be touched.

One test is left out on purpose: test_rehearsal_on_record_was_made_by_the_present_code compares
the checksums of the code with those the stored rehearsal recorded, so it fails for ANY change of
a pipeline file. It shows that an edit after the rehearsal is noticed; it does not show that the
behaviour of a repair is tested.

    usage: python -B rp02_mutations.py <campaign folder> <clone> <out.json> [id id ...]
"""
from __future__ import annotations

import json
import os
import pathlib
import shutil
import subprocess
import sys
import time

E = "experiments/110_round3_test"
TESTS = [f"{E}/test_r3_pipeline.py", f"{E}/test_r3_ext.py", f"{E}/test_r3_protocol.py", f"{E}/test_r3_repair.py",
         "experiments/112_round3_stats/test_r3_analyse.py"]
SKIP = "not test_rehearsal_on_record_was_made_by_the_present_code"

# (id, finding, file, text taken out, text put in, what the mutation undoes)
M = [
    ("M01", "leakage-1 code-4", f"{E}/r3_run.py",
     "        differ = [n for n in RL.SEALED_NAMES if recorded.get(n) != now[n]]", "        differ = []",
     "stage 1 no longer refuses when what it computes differs from predictions.sha256"),
    ("M02", "leakage-1", f"{E}/r3_tables.py",
     "    if fixed is None:\n        fixed = RL.check_predictions_fixed(run_dir)",
     "    if fixed is None:\n        fixed = dict(RL.read_sealed(run_dir) or {}, seal='unchecked')",
     "write_tables no longer verifies the three checksums"),
    ("M03", "leakage-1 code-4", f"{E}/r3_run.py",
     "    fixed = check_predictions_fixed(ctx[\"out\"], require_seal(ctx, \"tables\"))",
     "    require_seal(ctx, \"tables\")\n    fixed = check_predictions_fixed(ctx[\"out\"], None)",
     "the tables stage asks for --seal but no longer compares it"),
    ("M04", "leakage-1 code-4", f"{E}/r3_run.py",
     "    shas = check_predictions_fixed(out, require_seal(ctx, stage_name))",
     "    require_seal(ctx, stage_name)\n    shas = check_predictions_fixed(out, None)",
     "the neighbour stages ask for --seal but no longer compare it"),
    ("M05", "leakage-1", f"{E}/r3_analyse.py",
     "            fixed = _fixed_predictions(run, a.seal)", "            fixed = _fixed_predictions(run, None)",
     "the analysis no longer compares the seal given on the command line"),
    ("M06", "leakage-1", f"{E}/r3_analyse.py",
     "\"orbit_table_against_predictions\": _compare_with_predictions(run, table)})",
     "\"orbit_table_against_predictions\": {\"orbits\": int(len(table)), \"columns_compared\": [\"group\", \"in_scope\", \"P\"], \"equal\": True}})",
     "the analysis no longer compares the orbit table with predictions.csv (the function stays)"),
    ("M07", "leakage-1 statistics-11", f"{E}/r3_analyse.py",
     "        if cfg.get(\"phase\") == \"test\" and not a.seal:", "        if False:",
     "the analysis of a test run no longer needs --seal"),
    ("M08", "code-4", f"{E}/r3_lib.py",
     "    if prep_digest(run_dir) != got[\"prep_rows_of_selected_orbits\"]:", "    if False:",
     "the preparation rows of the selected orbits are no longer compared with their checksum"),
    ("M09", "leakage-15", f"{E}/r3_run.py",
     "        RL.check_all_sets_predicted(cfg)       # no neighbour of any set before the predictions of all sets are fixed", "        pass",
     "a neighbour stage of a test run no longer asks for the predictions of all sets"),
    ("M10", "leakage-15 leakage-16 code-4", f"{E}/r3_run.py",
     "    rules_of_a_test_run(cfg, a.stage, a.seal, name, a.manifest_sha256, freeze.get(\"manifest_sha256\"))", "    pass",
     "main() no longer applies the rules of a test run (--stage all, --seal, --manifest-sha256)"),
    ("M11", "leakage-15", f"{E}/r3_run.py", "    if stage == \"all\":", "    if False:", "--stage all is no longer refused in a test run"),
    ("M12", "leakage-2", f"{E}/r3_lib.py", "    \"data/raw/liliao_large/roadmap/Data/case1_classification.dat\",\n", "",
     "one raw catalogue file is taken off the list that the manifest must cover"),
    ("M13", "leakage-3", f"{E}/r3_sets.py", "        if fid == me:\n            continue\n", "",
     "comparator NN no longer leaves out the orbit itself"),
    ("M14", "leakage-3", f"{E}/r3_analyse.py", "        if \"nearest_development_orbit\" in res:\n            nd = res[\"nearest_development_orbit\"]",
     "        if False:\n            nd = res[\"nearest_development_orbit\"]", "the clause on NN is no longer appended to the sentence"),
    ("M15", "leakage-3", f"{E}/r3_run.py", "            extra.update(S.nearest_development_orbit(cfg, sc, i))       # comparator NN: from the id alone", "            pass",
     "stage 1 no longer writes the columns of NN"),
    ("M16", "leakage-4", f"{E}/r3_analyse.py", "        if \"without_stratum\" in res and res[\"without_stratum\"][\"in_scope_orbits_of_the_level\"]:", "        if False:",
     "the clause 'without the band st2' is no longer appended"),
    ("M17", "leakage-6", f"{E}/r3_predict.py",
     "    if stored_is_verdict and stored is not None and stored.get(\"verdict\") in (\"stable\", \"unstable\", \"undecided\"):",
     "    if stored is not None and stored.get(\"verdict\") in (\"stable\", \"unstable\", \"undecided\"):",
     "the stored label of opening 1 again stands in for a missing computed verdict"),
    ("M18", "leakage-7", f"{E}/r3_run.py", "                extra[\"named_under_data\"] = int(int(e[\"lin_seed_index\"]) in named_pos)", "                pass",
     "stage 1 no longer marks the two candidates of C2 named under data/"),
    ("M19", "leakage-7", f"{E}/r3_analyse.py",
     "    (\"named_under_data\", 1, \"the candidate is named in a file under data/ that the exclusion search did not read (set C2)\"),\n", "",
     "the analysis no longer lists a marked candidate of C2 apart"),
    ("M20", "leakage-14", f"{E}/r3_analyse.py", "        if sel_c.get(\"linearly_stable_candidates_examined\") is not None:", "        if False:",
     "the clause on candidates out of scope is no longer appended"),
    ("M21", "leakage-14", f"{E}/r3_run.py",
     "\"of_them_out_of_scope\": int(by_group.get(\"short_horizon\", 0) + by_group.get(\"out_of_scope_other\", 0)),", "\"of_them_out_of_scope\": 0,",
     "stage 1 writes 0 for the number of linearly stable candidates out of scope"),
    ("M22", "leakage-14 statistics-10", f"{E}/r3_tables.py", "\"for_the_sentences\": sel.get(\"for_the_sentences\"),", "\"for_the_sentences\": None,",
     "the tables stage no longer hands the counts of stage 1 to the analysis"),
    ("M23", "leakage-16", f"{E}/r3_lib.py", "        if m_old != m_new:", "        if False:", "a run folder may be continued under another manifest"),
    ("M24", "leakage-16", f"{E}/r3_analyse.py", "            if len(manifests) and (len(distinct) != 1 or distinct[0] in (\"None\", \"\")):", "            if False:",
     "--conclude no longer asks for one manifest checksum"),
    ("M25", "leakage-16", f"{E}/r3_run.py", "    if stage == \"predict\" and not manifest_given:", "    if False:",
     "stage 1 of a test run no longer needs --manifest-sha256"),
    ("M26", "leakage-16", f"{E}/r3_run.py", "    if manifest_given and str(manifest_given).strip().lower() != str(manifest_now):", "    if False:",
     "the manifest checksum given is no longer compared with the manifest"),
    ("M27", "statistics-1", f"{E}/r3_analyse.py",
     "        w = Wm[:, o] * ~np.isnan(self.xs[cand][o])\n        return (expanded_percentile(lr[o], w, 84) - expanded_percentile(lr[o], w, 16)) / 2",
     "        w = Wm[:, o] * (self.E.code[o] == 0)\n        return (expanded_percentile(lr[o], w, 84) - expanded_percentile(lr[o], w, 16)) / 2",
     "the denominator of bar D3 is taken over all radii inside the ladder, not over the orbits that enter x of P"),
    ("M28", "statistics-1", f"{E}/r3_analyse.py",
     "    if value is None or (isinstance(value, float) and math.isnan(value)):\n        return None",
     "    if value is None or (isinstance(value, float) and math.isnan(value)):\n        return True",
     "a bar whose statistic has no value counts as met"),
    ("M29", "statistics-2", f"{E}/r3_analyse.py", "        if res.get(\"x_law\"):\n            xl = res[\"x_law\"]", "        if False:\n            xl = res[\"x_law\"]",
     "the clause on the rules that know X is no longer appended"),
    ("M30", "statistics-4", f"{E}/r3_analyse.py",
     "    res[\"reported_apart_flags\"] = _flag_blocks(o, rows, ids, E, preds, scope, extra, ref, D, W1)", "    res[\"reported_apart_flags\"] = {}",
     "the orbits to be reported apart are no longer listed"),
    ("M31", "statistics-5", f"{E}/r3_analyse.py", "    elif cat and \"not met\" in (v[\"L\"], v[\"H\"]) and v[\"U\"] != \"met\":",
     "    elif cat and not (v[\"L\"] == \"met\" and v[\"H\"] == \"met\"):", "pattern 'catalogue families only' as before the repair"),
    ("M32", "statistics-5", f"{E}/r3_analyse.py", "    elif all(v[k] == \"not met\" for k in CONCLUSION_SETS):",
     "    elif not any(v[k] in (\"met\", \"level only\") for k in CONCLUSION_SETS):", "pattern 'none' as before the repair"),
    ("M33", "statistics-7", f"{E}/r3_analyse.py", "        sentence += CLAUSES[\"censored\"].format(", "        sentence += \"\" and CLAUSES[\"censored\"].format(",
     "the clause on censored radii is no longer appended"),
    ("M34", "statistics-8", f"{E}/r3_analyse.py", "            return (Wm @ (self.k[cand] / nn)) / n", "            return (Wm @ self.k[cand]) / (Wm @ self.E.n_near)",
     "the 'orbit-weighted' share is the pooled share again"),
    ("M35", "statistics-10", f"{E}/r3_analyse.py",
     "    n_failed = int(sel_s.get(\"predictions_failed_on_a_candidate_not_found_linearly_unstable\") or 0)", "    n_failed = 0",
     "failed predictions no longer count in the 5 % rule"),
    ("M36", "statistics-10", f"{E}/r3_run.py", "\"predictions_failed_on_a_candidate_not_found_linearly_unstable\": failed_not_unstable},",
     "\"predictions_failed_on_a_candidate_not_found_linearly_unstable\": 0},", "stage 1 writes 0 for the number of failed predictions"),
    ("M37", "statistics-10", f"{E}/r3_analyse.py", "        if b[\"statistic\"] in X_STATISTICS and share_no_radius > MAX_SHARE_NO_RADIUS:", "        if False:",
     "the 5 % rule no longer acts"),
    ("M38", "statistics-11", f"{E}/r3_analyse.py", "            if open_options:", "            if False:", "the open options are no longer refused in a test run"),
    ("M39", "statistics-11", f"{E}/r3_analyse.py", "        if cfg.get(\"phase\") == \"test\" and planned != NEIGHBOURS_PER_RUNG:", "        if False:",
     "a test config with another number of neighbours per rung is no longer refused"),
    ("M40", "statistics-11 code-1", f"{E}/r3_analyse.py", "    if planned_neighbours is not None:\n        planned = np.full(len(rungs), float(planned_neighbours))",
     "    if False:\n        planned = np.full(len(rungs), float(planned_neighbours))", "the planned number of neighbours is again the largest count seen"),
    ("M41", "statistics-15", f"{E}/r3_analyse.py", "        if set_name == \"L\" and set_verdict == \"not met\":", "        if False:",
     "the clause on the power of bar L2 is no longer appended"),
    ("M42", "code-1", f"{E}/r3_tables.py", "        row[\"complete\"] = int(len(recs) == len(ladder) * n_nb and row[\"n_linear_errors\"] == 0",
     "        row[\"complete\"] = int(len(recs) >= 0.75 * len(ladder) * n_nb and row[\"n_linear_errors\"] == 0",
     "an orbit with a missing neighbour record is again complete"),
    ("M43", "code-2", f"{E}/r3_run.py",
     "                continue\n            curve = T.share_curve(recs, int(e[\"n_periods\"]), float(mu[e[\"id\"]]))",
     "                raise SystemExit('REFUSED: main runs not complete')\n            curve = T.share_curve(recs, int(e[\"n_periods\"]), float(mu[e[\"id\"]]))",
     "the second measurement stops again when one orbit has incomplete main runs"),
    ("M44", "code-3", f"{E}/r3_run.py", "    if info and info.get(\"failed_ids\"):", "    if False:", "a lost job no longer stops stage 1 (the helper does nothing)"),
    ("M45", "code-3", f"{E}/r3_run.py", "        _stop_on_lost_jobs(info_, \"prediction\", name)", "        pass", "a lost prediction job no longer stops stage 1 (one call taken out)"),
    ("M46", "code-6", f"{E}/r3_workers.py",
     "    return status == \"not_attempted_linearly_unstable\" and (direct_label or {}).get(\"verdict\") in (\"stable\", \"undecided\")", "    return False",
     "no second pass of the twist"),
    ("M47", "code-11", f"{E}/r3_lib.py",
     "        tmp = path.with_name(path.name + \".rewrite_tmp\")\n        with open(tmp, \"w\") as fh:\n            fh.write(\"\".join(json.dumps(r) + \"\\n\" for r in keep))\n"
     "            fh.flush()\n            os.fsync(fh.fileno())\n        os.replace(tmp, path)",
     "        path.write_text(\"\".join(json.dumps(r) + \"\\n\" for r in keep))",
     "error lines are dropped by rewriting the file in place, as before the repair"),
    ("M48", "code-11", f"{E}/r3_run.py", "        RL.log_start(out, SCRIPT, st)        # a stage that is killed leaves this line and no line in stages.jsonl", "        pass",
     "main() no longer logs the start of a stage"),
    ("M49", "code-11", f"{E}/r3_run.py", "    if ROOT.resolve() not in out.parents:", "    if False:", "an out_root outside the campaign folder is no longer refused with a clear message"),
    ("M50", "code-12", f"{E}/r3_analyse.py", "    if \"smallest_mismatch_A_other_K\" in o.columns:", "    if False:", "the margin of the K threshold is no longer reported"),
    ("M51", "code-14", f"{E}/r3_analyse.py", "            for col_ in (\"primary_name\", \"primary\"):", "            for col_ in (\"primary\",):", "the column lookup reads 'primary' only"),
    ("M52", "statistics-12", f"{E}/r3_analyse.py", "            closed=_f(e.get(\"share_of_the_distance_closed\"), 2, True))", "            closed=\"-\")",
     "the share of the distance that closed is no longer filled in"),
    ("M53", "statistics-9", f"{E}/r3_analyse.py", "N=N_txt, ba_in=_f(ba_in))", "N=N_txt, ba_in=\"-\")", "the in-scope balanced accuracy is no longer filled into the sentence of A3"),
    ("M54", "leakage-15", f"{E}/r3_lib.py", "    if missing:\n        raise SystemExit(f\"REFUSED: no predictions.sha256 yet for the sets {missing}.",
     "    if False:\n        raise SystemExit(f\"REFUSED: no predictions.sha256 yet for the sets {missing}.", "check_all_sets_predicted no longer refuses a missing set"),
    ("M55", "statistics-1", f"{E}/r3_analyse.py", "            sentence += CLAUSES[\"c3_D\"].format(", "            sentence += \"\" and CLAUSES[\"c3_D\"].format(",
     "the clause on what C3 scored against D1 and D2 is no longer appended"),
    ("M56", "code-2", f"{E}/r3_run.py", "            if e[\"id\"] not in plan[\"orbits\"]:          # left out: its main runs are not complete\n                continue\n", "",
     "the neighbour stage no longer skips an orbit that the plan left out"),
]


def run_tests(clone, timeout=900):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    env.pop("RFI_UNSEAL_LOCKBOX", None)
    cmd = [str(clone / ".env/bin/python"), "-B", "-m", "pytest", *TESTS, "-q", "-p", "no:cacheprovider", "--tb=no", "-rf", "-k", SKIP]
    r = subprocess.run(cmd, cwd=str(clone), env=env, capture_output=True, text=True, timeout=timeout)
    failed = sorted({ln.split(" ", 1)[1].split(" - ")[0].split("::", 1)[-1] for ln in r.stdout.splitlines() if ln.startswith(("FAILED ", "ERROR "))})
    tail = [ln for ln in r.stdout.splitlines() if ln.strip()][-1] if r.stdout.strip() else r.stderr[-300:]
    return failed, tail


def main():
    root, clone, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
    only = set(sys.argv[4:])
    assert root.resolve() not in clone.resolve().parents and not (clone / "ROUND3_FREEZE_MANIFEST.txt").exists()
    results = json.loads(out.read_text()) if out.exists() else {}
    for mid, finding, rel, old, new, what in M:
        if only and mid not in only:
            continue
        src = (root / rel).read_text()
        n = src.count(old)
        entry = {"finding": finding, "file": rel, "what_the_mutation_undoes": what, "occurrences_of_the_text": n}
        if n != 1:
            entry["outcome"] = "NOT RUN: the text to take out does not occur exactly once"
        else:
            t0 = time.time()
            (clone / rel).write_text(src.replace(old, new))
            try:
                failed, tail = run_tests(clone)
            finally:
                shutil.copyfile(root / rel, clone / rel)
            entry.update(tests_that_fail=failed, n_fail=len(failed), last_line=tail, seconds=round(time.time() - t0, 1),
                         outcome="caught" if failed else "NOT CAUGHT: every test passes with the repair taken out")
        results[mid] = entry
        out.write_text(json.dumps(results, indent=1) + "\n")
        print(mid, finding, "|", entry["outcome"], "|", (entry.get("tests_that_fail") or [])[:3], flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
