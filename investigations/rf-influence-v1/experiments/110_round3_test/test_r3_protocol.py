"""Experiment 110: tests that the protocol text of round 3, the list file of the freeze and the
code agree.

STATUS ON 26 DECEMBER 2026: DEVELOPMENT PHASE. Nothing here is frozen and nothing here is a test
result. No orbit of a test set is read, prepared, predicted or measured by this file: it reads the
protocol text, the list file, the two config files, the constants of r3_analyse.py and the C3
file, and it labels nothing but one made-up record that the labeller must refuse.

Run from the campaign folder (2 s):
    .env/bin/python -B -m pytest experiments/110_round3_test/test_r3_protocol.py -q -p no:cacheprovider

What is shown
    1. PART 1 of FREEZE_FILES.txt is exactly r3_lib.FREEZE_FILES (the files the pipeline requires
       in the manifest); every file of both parts exists; no path lies under a sealed/ folder.
    2. Every line of Appendix A of PROTOCOL_ROUND3.md ("the registered numbers as the code holds
       them") is rebuilt here from config_round3.json, from r3_analyse.REGISTERED and from the C3
       file, and is found word for word in the protocol. `appendix_lines()` is the one place where
       those lines are made; `python test_r3_protocol.py --print` prints them.
       Added after the reviews of 26 December 2026: the same for Appendix C, the fixed sentences
       of the conclusion as r3_analyse.py holds them (`sentence_lines()`;
       `python test_r3_protocol.py --print-sentences`).
    3. The protocol keeps the wording rules of the campaign (no bare use of the labeller's two
       verdict words, none of the excluded words).
    4. `r3_workers.label_direct` gives the frozen labeller's own refusal for a lock-box record that
       is not of the opened family.
    5. The config of the test names its phase and carries no draft mark.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import sys

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
sys.dont_write_bytecode = True

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import r3_lib as RL  # noqa: E402

PROTOCOL = ROOT / "PROTOCOL_ROUND3.md"
LIST_FILE = HERE / "FREEZE_FILES.txt"
SETS = ("A", "D", "C2", "L", "H", "U")


def _config():
    return json.loads((HERE / "config_round3.json").read_text())


def _g(x):
    """A number as the appendix prints it."""
    return f"{float(x):.6g}"


def list_file_parts():
    """(part 1, part 2) of FREEZE_FILES.txt: the path lines before and after the PART 2 mark."""
    part, parts = 0, ([], [])
    for ln in LIST_FILE.read_text().splitlines():
        ln = ln.strip()
        if ln.startswith("# PART 1"):
            part = 0
        elif ln.startswith("# PART 2"):
            part = 1
        if ln and not ln.startswith("#"):
            parts[part].append(ln)
    return parts


def appendix_lines():
    """The lines of Appendix A of the protocol, from the files that the test run reads."""
    import r3_analyse as AN
    cfg = _config()
    cand = cfg["candidates"]
    geo, pe, rep = cand["comparator_C2_rho_geo"], cand["primary_P"], cand["reported_no_bar"]
    out = []
    out.append(f"candidates: f_1 = f_2 = {_g(geo['f1_f2'])}; f_3 = {_g(geo['f3'])}; f_4 = {_g(geo['f4'])}; C_E = {_g(pe['C_E'])}; "
               f"C_N = {_g(rep['PN']['C_N'])}; constant of rho_cov_c = {_g(rep['rho_cov_c']['constant'])}; line order at most {geo['order_cap']}; share {_g(geo['share'])}")
    out.append(f"cloud of rho_geo and E_perp: {geo['n_directions']} directions, seed {geo['direction_seed']}, every {geo['phase_step']}nd of {geo['n_phases']} phases; "
               f"dense cloud: {rep['rho_cov_c']['n_directions']} directions, seed {rep['rho_cov_c']['direction_seed']}, every phase")
    out.append(f"E_perp: {pe['n_shape_directions']} directions; turning-point floor {_g(pe['turning_point_floor'])}; eigenvalue tolerance {_g(pe['eigenvalue_tolerance'])}; "
               f"reported apart above {pe['turning_points_reported_apart_above']} turning points")
    po = cand["primitive_orbit"]
    out.append(f"K and m: K from 1 to {po['K_max']}; state mismatch below {_g(po['method_A_state_mismatch_below'])}; off-class amplitude below "
               f"{_g(po['method_B_off_class_amplitude_below'])}; eigenvalue distance below {_g(po['method_B_eigenvalue_distance_below'])}; {po['method_B_samples']} samples")
    sc = cfg["scope"]
    out.append(f"scope: angles at least {_g(sc['min_angle_distance_from_0_and_half'])} from 0 and from 1/2; at least {sc['min_turns_in_horizon']} turns; lines of order at most {sc['max_line_order']}")
    lab = cfg["label"]
    out.append(f"label v2: c_linear = {_g(lab['c_linear'])}; g_growth = {_g(lab['g_growth'])}; MEGNO at most {_g(lab['megno_max'])}; energy error at most {_g(lab['energy_max'])}")
    out.append(f"rho_50: level {_g(cfg['rho50']['level'])}; censor factor {_g(cfg['rho50']['censor_factor'])}")
    rc = cfg["recheck_tol"]
    out.append(f"re-check: enabled {rc['enabled']}; every {rc['k_step']}th neighbour index; tolerance {_g(rc['tol'])}")
    out.append(f"strata: large displacement above {_g(cfg['strata']['large_displacement_threshold'])}; worker processes: {cfg['workers']} by default, "
               f"any number from 1 to {cfg['max_workers']} allowed; frozen config SHA-256 {cfg['frozen_config']['sha256']}")
    c3 = json.loads((ROOT / cand["comparator_C3"]["file"]).read_text())["radii"]
    out.append(f"C3 file SHA-256 {cand['comparator_C3']['sha256']}")
    nn = rep["NN"]
    out.append(f"comparator NN: file {nn['file']} SHA-256 {nn['sha256']}; far: more than {nn['far_above_grid_steps']} grid steps")
    for s in SETS:
        e, R = cfg["sets"][s], AN.REGISTERED[s]
        lad = e["rho_ladder"]
        out.append(f"set {s}: ladder of {len(lad)} rungs: " + ", ".join(_g(r) for r in lad))
        line = f"set {s}: {e['n_neighbours']} neighbours per rung; {e['horizon']['n_periods']} periods (half horizon {e['horizon']['mid']}); label source {e['label_source']}"
        if "quota" in e:
            line += "; quota " + ", ".join(f"{k} {v}" for k, v in e["quota"].items())
        if "search_limits" in e:
            line += "; search limit " + ", ".join(f"{k} {v}" for k, v in e["search_limits"].items())
        if "measure_groups" in e:
            line += "; measured groups " + ", ".join(e["measure_groups"])
        out.append(line)
        if "candidates_sha256" in e:
            out.append(f"set {s}: candidate file {e['candidates_file']} SHA-256 {e['candidates_sha256']}")
        if "candidates_named_in_files_under_data" in e:
            out.append(f"set {s}: candidates named in files under data/ at the draw positions "
                       + ", ".join(str(v) for v in e["candidates_named_in_files_under_data"]["draw_positions"]) + " (counted from 0)")
        if "NN_key" in e:
            out.append(f"set {s}: comparator NN from the development orbits of key {e['NN_key']}")
        if "generator" in e:
            g = e["generator"]
            out.append(f"set {s}: generator {g['module']} SHA-256 {g['sha256']}; {e['n_candidates_expected']} candidates")
            if "snapshot_sha256" in g:
                out.append(f"set {s}: stored list {g['snapshot_file']} SHA-256 {g['snapshot_sha256']}")
        if "exclusion_list" in e:
            out.append(f"set {s}: exclusion list {e['exclusion_list']['file']} SHA-256 {e['exclusion_list']['sha256']}")
        if "second_measurement" in e:
            m = e["second_measurement"]
            out.append(f"set {s}: second measurement at {m['n_periods']} periods (also read at {m['mid']}); groups " + ", ".join(m["groups"])
                       + (f"; earliest {m['first_n']} orbits" if "first_n" in m else "") + f"; rungs {m['rungs']}")
        st = e.get("strata") or {}
        if "X_band_edges" in st:
            out.append(f"set {s}: bands of X with edges " + ", ".join(_g(v) for v in st["X_band_edges"]))
        if "beta_band" in st:
            out.append(f"set {s}: band of beta from {_g(st['beta_band'][0])} to {_g(st['beta_band'][1])}")
        for b in list(R["bars"]) + ([R["orbit_level_bar"]] if R.get("orbit_level_bar") else []):
            out.append(f"bar {b['id']}: {b['statistic']} {b['op']} {_g(b['value'])}")
        ref = R["reference_rho"]
        out.append(f"set {s}: uninformative below {R['min_in_scope']} in-scope orbits scored; smallest class of the orbit-level outcome {R['min_class']}; "
                   f"reference distance {_g(ref) if not isinstance(ref, str) else ref}"
                   + (("; also " + ", ".join(_g(v) for v in R["reported_rhos"])) if R["reported_rhos"] else "")
                   + f"; C3 = {_g(c3[s] if not isinstance(c3[s], dict) else c3[s].get('C3', c3[s].get('value')))}")
        assert abs(float(R["c3"]) / float(_c3_value(c3[s])) - 1.0) < 1e-9
    U = AN.REGISTERED["U"]
    out.append(f"set U: at least {U['min_inside_ladder']} radii inside the ladder; spread of at least {_g(U['min_spread_for_second_bar'])} decades for bar U2; "
               f"top rung: share above {_g(U['top_rung_rule']['share_above'])} on at most {_g(U['top_rung_rule']['max_share_of_orbits'])} of the orbits; "
               f"second measurement: {U['second_measurement']['planned_orbits']} orbits, at least {U['second_measurement']['min_scored']} scored, "
               f"median change at most {_g(U['second_measurement']['max_abs_median_change'])} decades")
    out.append(f"sets H and U: qualifying sentence when more than {_g(AN.REGISTERED['H']['large_displacement_qualifier'])} of the in-scope orbits are flagged large displacement")
    out.append(f"horizon hypothesis (set D): {AN.REGISTERED['D']['horizon']['main']} against {AN.REGISTERED['D']['horizon']['long']} periods; uninformative below "
               f"{AN.REGISTERED['D']['horizon']['min_pairs']} scored short-horizon orbits")
    # one third is printed as a fraction and the share 1 in words: "0.333333" is not one third, and
    # "fewer than 1 of its 32" reads as an empty rung (findings coldread-F7, -F8 and repairs-R8)
    assert AN.MAX_SHARE_OUTSIDE_LADDER == 1.0 / 3.0 and AN.MIN_NEIGHBOURS_SHARE == 1.0
    out.append(f"every set: uninformative when more than 1/3 of the in-scope radii lie outside the ladder or more than "
               f"{_g(AN.MAX_SHARE_TECHNICAL)} of the in-scope orbits fail technically; a bar on x is not met when P gives no finite radius for more than "
               f"{_g(AN.MAX_SHARE_NO_RADIUS)} of them; technical failure: an orbit with a rung that holds fewer than all of its "
               f"{AN.NEIGHBOURS_PER_RUNG} planned neighbours (a share below 1)")
    out.append(f"analysis: {AN.VERSION.split(' (')[0]}; {AN.N_BOOT} resamples; {AN.N_PERM} shuffles; seed {AN.SEED}; 13 deciding bars")
    return out


def sentence_lines():
    """The lines of Appendix C of the protocol: every fixed text of the conclusion, as the
    analysis script holds it (placeholders in braces are filled by the script)."""
    import r3_analyse as AN
    out = [f"rule: {AN.RULE_TEXT}"]
    for (name, verdict), text in AN.SENTENCES.items():
        who = {"A-orbit": "set A, orbit-level", "HZ": "horizon hypothesis"}.get(name, f"set {name}")
        out.append(f"{who}, {verdict}: {text}")
    out.append(f"qualification for large displacements:{AN.QUALIFIER_LARGE_DISPLACEMENT}")
    for key, text in AN.CLAUSES.items():
        out.append(f"clause {key}:{text}")
    for key, text in AN.CONCLUSIONS.items():
        out.append(f"pattern {key}: {text}")
    for key, text in AN.U_WORDS.items():
        out.append(f"words for set U, {key}: {text}")
    return out


def _c3_value(v):
    return v if not isinstance(v, dict) else v.get("C3", v.get("value"))


# ---------------------------------------------------------------------------------------------
def test_list_file_equals_the_tuple_of_the_pipeline():
    p1, p2 = list_file_parts()
    assert len(set(p1 + p2)) == len(p1 + p2)
    assert sorted(p1) == sorted(RL.FREEZE_FILES)
    assert not set(p2) & set(RL.FREEZE_FILES)
    missing = [f for f in p1 + p2 if not (ROOT / f).exists()]
    assert missing == [], missing
    assert not [f for f in p1 + p2 if "sealed" in f.split("/")]
    for f in ("PROTOCOL_ROUND3.md", "experiments/110_round3_test/FREEZE_FILES.txt", "experiments/110_round3_test/config_round3.json",
              "experiments/110_round3_test/r3_analyse.py", "experiments/100_label_repair/label_v2.py", "src/rfi_r3/catalog_round3.py",
              "env/lock.yml", "env/explicit-lock.txt", "env/environment.yml", "notes/13_round3_statistics.md"):
        assert f in p1, f
    for f in ("LOGBOOK.md", "results/registry.csv", "ROUND3_FREEZE_MANIFEST.txt"):
        assert f not in p1 + p2
    assert len(RL.freeze_lines(tuple(p1 + p2))) == len(p1) + len(p2)


def test_manifest_is_absent_and_this_file_writes_none():
    # the manifest is the coordinator's act; in the development phase it does not exist
    src = pathlib.Path(__file__).read_text()
    assert "MANIFEST.write" not in src.replace('"MANIFEST.write"', "")
    cfg = _config()
    assert cfg["phase"] == RL.PHASE_TEST
    if not RL.MANIFEST.exists():
        import pytest
        with pytest.raises(SystemExit):
            RL.check_freeze(cfg)


def test_appendix_of_the_protocol_holds_the_numbers_of_the_code():
    text = PROTOCOL.read_text()
    lines = appendix_lines()
    missing = [ln for ln in lines if ln not in text]
    assert missing == [], missing
    assert len(lines) >= 55


def test_appendix_C_of_the_protocol_holds_the_sentences_of_the_script():
    text = PROTOCOL.read_text()
    lines = sentence_lines()
    missing = [ln[:80] for ln in lines if ln not in text]
    assert missing == [], missing
    assert len(lines) >= 40 and "## Appendix C." in text


def test_thirteen_bars_and_the_rules_added_after_the_reviews_are_in_the_protocol():
    import r3_analyse as AN
    text = PROTOCOL.read_text()
    n = sum(len(d["bars"]) + (1 if d.get("orbit_level_bar") else 0) for d in AN.REGISTERED.values())
    assert n == 13 and "### 7.3 The thirteen deciding bars" in text and "twelve deciding bars" not in text.lower()
    assert "bar D3: ratio_half_width_x_P_to_radii <= 0.8" in text
    assert "@@" not in text                                            # no number of the text is left open
    assert "0.333333" not in text and "fewer than 1 of its 32" not in text and "a neighbour cloud at distance rho" not in text
    for phrase in ("--manifest-sha256", "--seal", "stage_starts.jsonl", "at most three times", "never replaced",
                   "the earliest 10 in-scope orbits of each set in selection order", "notes/15_round3_review_response.md",
                   # added after the last check before the freeze (notes/17_prefreeze_response.md)
                   "notes/17_prefreeze_response.md", "notes/16_prefreeze_testpath.md", "notes/16_prefreeze_repairs.md",
                   "notes/16_prefreeze_coldread.md", "free between 1 and 12", "ended_with_jobs_in_error",
                   "at least half of a cloud of neighbours at distance rho is regular over"):
        assert phrase in text, phrase
    for n_sec in range(1, 22):                                          # section 10 holds the limits 10.1 to 10.21
        assert f"**10.{n_sec} " in text, n_sec


def test_protocol_names_every_file_of_part_1_group_heads_and_the_sections():
    text = PROTOCOL.read_text()
    for n, head in enumerate(("What is tested and why", "Terms", "The rule and the candidates", "The scope condition",
                              "The outcome label and the measured radius", "The test sets", "Hypotheses, deciding bars",
                              "Order of operations", "Budget", "Limits known in advance", "What each pattern of outcomes means"), start=1):
        assert re.search(rf"^## {n}\. {re.escape(head)}", text, flags=re.M), head
    assert "experiments/110_round3_test/FREEZE_FILES.txt" in text and "ROUND3_FREEZE_MANIFEST.txt" in text
    assert text.count("DEVELOPMENT PHASE") >= 1
    p1, p2 = list_file_parts()
    assert f"{len(p1)} files" in text and f"{len(p2)} files" in text


def test_wording_rules_of_the_protocol():
    text = PROTOCOL.read_text()
    low = text.lower()
    for word in ("proves", "novel", "new discovery"):
        assert word not in low, word
    assert not re.search(r"\bfirst\b", low)
    # the labeller's two verdict words never stand alone
    bare = [m.start() for m in re.finditer(r"\b(?:un)?stable\b", low) if low[max(0, m.start() - 9):m.start()] != "linearly "]
    assert bare == [], [text[max(0, i - 40):i + 20] for i in bare[:5]]
    # "forever" only where the owner's question or the theorem is quoted, never beside a measurement
    for m in re.finditer(r"forever", low):
        ctx = low[max(0, m.start() - 400):m.start() + 200]
        assert ("owner" in ctx) or ("theorem" in ctx) or ("all time" in ctx), text[max(0, m.start() - 80):m.start() + 40]


def test_label_direct_refuses_a_lock_box_record_that_is_not_of_the_opened_family():
    import r3_workers as W
    from rfi import labels
    # a made-up record: nothing of a catalogue is read; the id alone marks it as lock-box
    rec = {"id": "liliao_large:spatial10059:made_up_for_a_test", "dim": 2, "masses": [1.0, 1.0, 1.0], "period": 1.0,
           "q0": [[1.0, 0.0], [-0.5, 0.8], [-0.5, -0.8]], "v0": [[0.0, 0.5], [-0.4, -0.25], [0.4, -0.25]], "relative_rotation": 0.0}
    assert labels.is_lockbox(rec)
    lab = W.label_direct(rec)
    assert lab["verdict"] == "sealed" and lab["runs"] == []
    for tok in labels.LOCKBOX_TOKENS:
        if tok != "nonhier135445":
            assert W.label_direct(dict(rec, id=f"made_up:{tok}:0"))["verdict"] == "sealed"


def test_config_of_the_test_is_not_marked_as_a_draft():
    cfg = _config()
    assert cfg["phase"] == "test" and "draft" not in cfg["config_name"].lower() and "DRAFT" not in cfg["status"]
    assert cfg["order_of_sets"] == list(SETS) and sorted(cfg["sets"]) == sorted(SETS)
    assert cfg["sets"]["A"]["label_source"] == "labeller_A_rung0_direct"
    assert all(cfg["sets"][s]["label_source"] == "labeller_A_rung0" for s in SETS if s != "A")
    assert not os.environ.get("RFI_UNSEAL_LOCKBOX")


if __name__ == "__main__":
    if "--print" in sys.argv:
        print("\n".join(appendix_lines()))
    if "--print-sentences" in sys.argv:
        print("\n".join(sentence_lines()))
