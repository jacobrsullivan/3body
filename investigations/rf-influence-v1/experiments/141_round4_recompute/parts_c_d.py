#!/usr/bin/env python
"""Parts (c) and (d) of the independent recomputation of round 4 (PROTOCOL_ROUND4.md 13.5).

This script was written and is run AFTER the result of round 4 was known (LOGBOOK.md
entries 42 and 43; entry 43, correction 3, records that parts (c) and (d) had been run by
neither pass of the recomputation).  It lists; it decides nothing.

Protocol 13.5: "(c) the two sealed prediction files against each other (T_text), and the
second code with its own directions (T_own) and its own linear stability quantities, on
every selected orbit; (d) every bar again with those radii."

What it does for every set of a run folder that was run:

(c1) predictions.csv (the library, registered cloud, seed 1) against second_code.csv (the
     second code with the directions of the text, columns P_R_s1 and P_V_s1): the status of
     every selected orbit in both files, the relative difference abs(P second / P library - 1)
     of each form, the count beyond T_text, the largest difference with its orbit, the orbits
     on which one code alone gives a radius.  Written from protocol 7.1, 7.2 and from
     INTERFACE.md 5.1 and 5.3.  The counts are set beside the columns that stage seal wrote.
(c2) the second code with its own directions (columns P_R_own and P_V_own of the sealed
     second_code.csv; r4second.py forms that cloud on every call of its command line) against
     the library: the relative difference of each form, the count beyond T_own, the largest
     with its orbit.  The second code's own linear stability quantities: the columns eig_miss,
     krein_map_1, krein_map_2, flag_krein_differs, K_text_check and n_on_line of the sealed
     file, and, by one further call of functions of r4second.py (no cloud is formed), the
     angles of the two eigenvalues that the second code takes from its own return map, their
     moduli, and the scope conditions 3 to 5 of protocol 4.1 formed with those angles.
     Added in version 4, after the check: for every selected orbit for which the second code
     was NOT asked (the linearly unstable orbits), the largest eigenvalue modulus of the second
     code's own return map (integrate_flow and rotation12 of r4second.py, from the orb entry
     of prep.jsonl), beside the column mu of predictions.csv.
(d)  the first pass (recompute.py, loaded as a module and not changed) forms T1, T2, T3, the
     5 % rule, the uninformative conditions, word and class, bar C, the control check, the
     patterns, the mark and the combination three times: with the registered five evaluations
     (which must reproduce the pipeline's analysis files), with the own-direction radii in
     every one of the five places (one evaluation in place of five), and with the
     own-direction radii in the place of evaluation 2 while the other four stay.

Command:
    parts_c_d.py --run-folder <folder> --config <config> --out <folder> [--workers N]
                 [--no-stability-call] [--rerun-second-code]

Output in --out: parts_c_d_<set>.json, parts_c_d_conclusion.json, PARTS_C_D_REPORT.md,
SHA256_outputs.txt; with --rerun-second-code also <set>_second_code_rerun.csv and its console
text.  --out must lie
outside the run folder and outside results/137_round4_test.

Exit code: 0 no status differs, nothing lies beyond T_text or T_own, no decided bar lies on
the other side, no word changes, and no other difference of the kinds listed in
PARTS_C_D_README.md was found; 1 at least one such finding (the report is still written);
2 wrong command line; 3 refused, or a file that is needed is missing (no report); 4 the
script ended with an error of its own (no result; the last console line then begins "ERROR").

It reads only: per set predictions.csv, second_code.csv, second_input.jsonl,
predictions.sha256, stages.jsonl (the records of stage seal), not_run.json, prep.jsonl (the
orb entry of the selected orbits for which the second code was not asked),
analysis/r4_analysis_<set>.json, and through recompute.py selection.json, orbit_table.csv,
share_curves.csv; in the root r4_conclusion.json and cost_after_main.json; the config.  It
opens no neighbour record, no list of a family and no pilot file, and imports nothing from
experiments/137_round4_test.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
           "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"

import sys

sys.dont_write_bytecode = True

import argparse
import csv
import hashlib
import importlib.util
import json
import math
import subprocess
import time

VERSION = "r4 parts c d 4 (28 December 2026)"   # version 1, as first tried, is kept in results/141_round4_recompute/parts_c_d/frozen_v1;
#                                                 version 3, as checked, in results/141_round4_recompute/parts_c_d/repair_v4
FORMS = ("R", "V")
HERE = os.path.dirname(os.path.realpath(__file__))
CAMPAIGN = os.path.realpath(os.path.join(HERE, "..", ".."))
RECOMPUTE_PATH = os.path.join(HERE, "recompute.py")
SECOND_REL = os.path.join("experiments", "136_round4_second_code", "code", "r4second.py")
SECOND_PATH = os.path.join(CAMPAIGN, SECOND_REL)
# stated checksums: recompute.py in LOGBOOK.md (entry of the first pass) and in the README of
# experiment 141; r4second.py on ROUND4_FREEZE_MANIFEST.txt and in protocol 7.3
STATED_SHA = {
    "experiments/141_round4_recompute/recompute.py": "18fc9f33fb8c58eb3094873b728cd5b4002fff33c7e967f5b23eab08a504c2e4",
    "experiments/136_round4_second_code/code/r4second.py": "94ed0627492536f66c2e7391ce90b5dfcc9becd6bff4cc60473b365f0a7143c1",
}
EIG_MISS_MAX = 1e-4          # case 4 of the rule text, as the second code holds it (EIG_MISS_MAX)
MAX_WORKERS = 4
EXIT_OK, EXIT_FINDINGS, EXIT_REFUSED, EXIT_ERROR = 0, 1, 3, 4
AFTER = ("made after the result of round 4 was known (LOGBOOK.md entries 42 and 43); "
         "the script lists and decides nothing")


class Refused(Exception):
    pass


# --------------------------------------------------------------------------------------
# small helpers (part (c) uses these and nothing of recompute.py)
# --------------------------------------------------------------------------------------

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def read_json(path):
    with open(path) as f:
        return json.load(f)


def read_jsonl(path):
    out = []
    with open(path) as f:
        for ln in f:
            if ln.strip():
                out.append(json.loads(ln))
    return out


def num(cell):
    """A cell as a double; an empty cell (or a text that is no number) is no value."""
    if cell is None:
        return None
    if isinstance(cell, bool):
        return None
    if isinstance(cell, (int, float)):
        return float(cell)
    s = str(cell).strip()
    if s == "":
        return None
    try:
        return float(s)
    except ValueError:
        return None


def radius(cell):
    """A radius of a form: a positive finite number, otherwise no radius (protocol 8.7)."""
    v = num(cell)
    if v is None or not math.isfinite(v) or not v > 0.0:
        return None
    return v


def is_one(cell):
    v = num(cell)
    return v is not None and v == 1.0


def same_double(a, b):
    return (a is None and b is None) or (a is not None and b is not None and a == b)


def rel(a, b):
    """abs(a / b - 1), the difference of protocol 7.2 (b is the library's value)."""
    return abs(a / b - 1.0)


def pct(values, q):
    """Percentile by the arithmetic of protocol 8.1, for finite values (descriptive only)."""
    v = sorted(values)
    n = len(v)
    if n == 0:
        return None
    pos = (q / 100.0) * (n - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if pos == lo or v[lo] == v[hi]:
        return v[lo]
    return v[lo] + (pos - lo) * (v[hi] - v[lo])


def jclean(obj):
    """JSON without NaN or Infinity tokens: infinities and NaN as text."""
    if isinstance(obj, dict):
        return {str(k): jclean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [jclean(v) for v in obj]
    if isinstance(obj, bool) or obj is None or isinstance(obj, (str, int)):
        return obj
    try:
        import numpy as np
        if isinstance(obj, np.bool_):
            return bool(obj)
        if isinstance(obj, np.integer):
            return int(obj)
        if isinstance(obj, np.floating):
            obj = float(obj)
    except ImportError:
        pass
    if isinstance(obj, float):
        if math.isnan(obj):
            return "nan"
        if obj == float("inf"):
            return "inf"
        if obj == float("-inf"):
            return "-inf"
        return obj
    return str(obj)


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def inside(path, folder):
    path = os.path.realpath(path)
    folder = os.path.realpath(folder)
    return path == folder or path.startswith(folder + os.sep)


def seal_lines(path):
    out = {}
    with open(path) as f:
        for ln in f:
            if ln.startswith("#") or not ln.strip():
                continue
            parts = ln.rstrip("\n").split("  ", 1)
            if len(parts) == 2:
                out[parts[1]] = parts[0]
    return out


def last_seal_records(path):
    recs = []
    if not os.path.exists(path):
        return recs
    with open(path) as f:
        for ln in f:
            if not ln.strip():
                continue
            try:
                d = json.loads(ln)
            except ValueError:
                continue
            if d.get("stage") == "seal" and isinstance(d.get("info"), dict) and "second_beyond_T_text" in d["info"]:
                recs.append(d)
    return recs


class Book:
    """Findings (they set exit code 1) and notes (they do not)."""

    def __init__(self):
        self.findings = []
        self.notes = []

    def finding(self, kind, where, text):
        self.findings.append({"kind": kind, "set": where, "text": text})

    def note(self, where, text):
        self.notes.append({"set": where, "text": text})


# --------------------------------------------------------------------------------------
# part (c1): the two sealed prediction files against each other
# --------------------------------------------------------------------------------------

LIB_STATUS = {"radius": "radius", "abstain": "abstain", "not_regular": "not_regular"}
STATUS_EQUAL = {("radius", "radius"), ("abstain", "abstain"), ("not_regular", "not asked")}
SECOND_COPIES = (("P_R_second", "P_R_s1"), ("P_V_second", "P_V_s1"), ("rho_geo_second", "rho_geo_s1"),
                 ("rho_res_second", "rho_res_s1"), ("E_perp_second", "E_perp_s1"))


def load_set_files(folder):
    need = ("predictions.csv", "second_code.csv", "second_input.jsonl", "predictions.sha256")
    for f in need:
        if not os.path.exists(os.path.join(folder, f)):
            raise Refused("file missing: %s" % os.path.join(folder, f))
    pred = read_csv(os.path.join(folder, "predictions.csv"))
    sec = read_csv(os.path.join(folder, "second_code.csv"))
    inp = read_jsonl(os.path.join(folder, "second_input.jsonl"))
    return pred, sec, inp


def part_c1(name, folder, pred, sec, inp, t_text, book, stamps):
    sec_by = {}
    for r in sec:
        if r["id"] in sec_by:
            book.finding("file", name, "second_code.csv holds the id %s more than once" % r["id"])
        sec_by[r["id"]] = r
    pred_ids = [p["orbit_id"] for p in pred]
    if len(set(pred_ids)) != len(pred_ids):
        book.finding("file", name, "predictions.csv holds an orbit id more than once")
    asked_ids = [p["orbit_id"] for p in pred if is_one(p.get("linearly_stable")) and (p.get("twist_status") or "").strip() == "ok"]
    inp_ids = [r.get("id") for r in inp]
    sec_ids = [r["id"] for r in sec]
    order_ok = asked_ids == inp_ids == sec_ids
    if not order_ok:
        book.finding("file", name, "the selected linearly stable orbits with twist status ok (%d), the lines of "
                     "second_input.jsonl (%d) and the rows of second_code.csv (%d) are not the same ids in the same order"
                     % (len(asked_ids), len(inp_ids), len(sec_ids)))
    for i in sec_ids:
        if i not in set(pred_ids):
            book.finding("file", name, "second_code.csv holds a row for %s, which predictions.csv does not select" % i)

    rows = []
    n = {"selected": len(pred), "asked": 0, "not_asked_linearly_unstable": 0, "status_equal": 0, "status_differs": 0,
         "both_codes_give_a_radius": 0, "one_code_alone_gives_a_radius": 0, "beyond_T_text": 0}
    by_pair = {}
    largest = {"both": None, "R": None, "V": None}
    largest_orbit = {"both": None, "R": None, "V": None}
    one_alone, differs, beyond_ids, both_abstain = [], [], [], []
    col = {"second_status": 0, "second_case": 0, "second_rel_diff_beyond_1e-9": 0, "second_rel_diff_not_the_same_double": 0,
           "second_beyond_T_text": 0, "second_only_one_code": 0, "number_cells_of_the_second_code_block": 0}
    col_examples = []
    cloud_q = {"rho_geo": None, "rho_res": None, "E_perp": None}
    for p in pred:
        oid = p["orbit_id"]
        s = sec_by.get(oid)
        ls = LIB_STATUS.get((p.get("prediction_kind") or "").strip(), "unknown (%s)" % p.get("prediction_kind"))
        if s is None:
            ss = "not asked" if ls == "not_regular" else "row absent"
        else:
            st = (s.get("status") or "").strip()
            ss = st if st in ("radius", "abstain", "failed") else "unknown (%s)" % st
        equal = (ls, ss) in STATUS_EQUAL
        by_pair[ls + " / " + ss] = by_pair.get(ls + " / " + ss, 0) + 1
        row = {"orbit": oid, "role": p.get("role"), "library_status": ls, "second_status": ss, "status_equal": equal,
               "library_abstain_reason": p.get("abstain_reason") or None,
               "second_case": (s.get("case") or None) if s is not None else None}
        if s is None and ls == "not_regular":
            n["not_asked_linearly_unstable"] += 1
        else:
            n["asked"] += 1
        n["status_equal" if equal else "status_differs"] += 1
        if ls == "abstain" and ss == "abstain":
            both_abstain.append({"orbit": oid, "library_abstain_reason": row["library_abstain_reason"],
                                 "second_case": row["second_case"], "second_note": s.get("note") or None})
        if not equal:
            differs.append({"orbit": oid, "library": ls, "second_code": ss, "library_abstain_reason": row["library_abstain_reason"],
                            "second_case": row["second_case"], "second_note": (s.get("note") or None) if s is not None else None})
        lib = {X: radius(p.get("P_" + X)) for X in FORMS}
        sc = {X: (radius(s.get("P_%s_s1" % X)) if s is not None else None) for X in FORMS}
        lib_gives = ls == "radius" and all(lib[X] is not None for X in FORMS)
        sec_gives = ss == "radius" and all(sc[X] is not None for X in FORMS)
        if ls == "radius" and not lib_gives:
            book.finding("file", name, "orbit %s: prediction_kind is radius and a cell P_R, P_V is not a positive finite number" % oid)
        if ss == "radius" and not sec_gives:
            book.finding("file", name, "orbit %s: status of the second code is radius and a cell P_R_s1, P_V_s1 is not a positive finite number" % oid)
        if ls != "radius" and any(lib[X] is not None for X in FORMS):
            book.finding("file", name, "orbit %s: prediction_kind is %s and a cell P_R, P_V holds a positive number" % (oid, ls))
        d = None
        for X in FORMS:
            row["P_%s_library" % X] = lib[X]
            row["P_%s_second_text_directions" % X] = sc[X]
            dx = rel(sc[X], lib[X]) if (lib_gives and sec_gives) else None
            row["rel_diff_" + X] = dx
            if dx is not None:
                d = dx if d is None else max(d, dx)
                if largest[X] is None or dx > largest[X]:
                    largest[X], largest_orbit[X] = dx, oid
        row["rel_diff"] = d
        only_one = (lib_gives != sec_gives) and not (ls == "not_regular" and s is None)
        row["one_code_alone_gives_a_radius"] = only_one
        if lib_gives and sec_gives:
            n["both_codes_give_a_radius"] += 1
        if only_one:
            n["one_code_alone_gives_a_radius"] += 1
            one_alone.append({"orbit": oid, "library": ls, "second_code": ss})
        beyond = d is not None and d > t_text
        row["beyond_T_text"] = beyond
        if d is not None and (largest["both"] is None or d > largest["both"]):
            largest["both"], largest_orbit["both"] = d, oid
        if beyond:
            n["beyond_T_text"] += 1
            beyond_ids.append({"orbit": oid, "rel_diff": d, "rel_diff_R": row["rel_diff_R"], "rel_diff_V": row["rel_diff_V"]})
        if s is not None and lib_gives and sec_gives:
            for q, a, b in (("rho_geo", "rho_geo", "rho_geo_s1"), ("rho_res", "rho_res", "rho_res_s1"), ("E_perp", "E_perp", "E_perp_s1")):
                va, vb = num(p.get(a)), num(s.get(b))
                if va is not None and vb is not None and math.isfinite(va) and math.isfinite(vb) and va != 0.0:
                    dq = rel(vb, va)
                    if cloud_q[q] is None or dq > cloud_q[q][0]:
                        cloud_q[q] = (dq, oid)
        # the columns that stage seal wrote into predictions.csv (INTERFACE.md 5.1)
        if s is not None:
            if (p.get("second_status") or "").strip() != (s.get("status") or "").strip():
                col["second_status"] += 1
                col_examples.append("%s: second_status %r, second_code.csv %r" % (oid, p.get("second_status"), s.get("status")))
            if (p.get("second_case") or "").strip() != (s.get("case") or "").strip():
                col["second_case"] += 1
                col_examples.append("%s: second_case %r, second_code.csv %r" % (oid, p.get("second_case"), s.get("case")))
            for a, b in SECOND_COPIES:
                if a in p and not same_double(num(p.get(a)), num(s.get(b))):
                    col["number_cells_of_the_second_code_block"] += 1
                    col_examples.append("%s: %s %r, %s %r" % (oid, a, p.get(a), b, s.get(b)))
            stated = num(p.get("second_rel_diff"))
            if not same_double(stated, d):
                col["second_rel_diff_not_the_same_double"] += 1
            if (stated is None) != (d is None) or (d is not None and abs(stated - d) > 1e-9):
                col["second_rel_diff_beyond_1e-9"] += 1
                col_examples.append("%s: second_rel_diff %r, formed here %r" % (oid, p.get("second_rel_diff"), d))
            if is_one(p.get("second_beyond_T_text")) != beyond:
                col["second_beyond_T_text"] += 1
                col_examples.append("%s: second_beyond_T_text %r, formed here %r" % (oid, p.get("second_beyond_T_text"), beyond))
            if is_one(p.get("second_only_one_code")) != only_one:
                col["second_only_one_code"] += 1
                col_examples.append("%s: second_only_one_code %r, formed here %r" % (oid, p.get("second_only_one_code"), only_one))
        else:
            if (p.get("second_status") or "").strip() not in ("not_asked", ""):
                col["second_status"] += 1
                col_examples.append("%s: second_status %r, and second_code.csv has no row" % (oid, p.get("second_status")))
        rows.append(row)

    stamp = {"rows_asked": 0, "second_sha256_differs": 0, "second_version_differs": 0, "library_sha256_differs": 0}
    for p in pred:
        if p["orbit_id"] not in sec_by:
            continue
        stamp["rows_asked"] += 1
        if "second_sha256" in p and (p.get("second_sha256") or "").strip() != stamps.get("second_sha256"):
            stamp["second_sha256_differs"] += 1
        if "second_version" in p and (p.get("second_version") or "").strip() != stamps.get("second_version"):
            stamp["second_version_differs"] += 1
        if "library_sha256" in p and stamps.get("library_sha256") and (p.get("library_sha256") or "").strip() != stamps.get("library_sha256"):
            stamp["library_sha256_differs"] += 1
    for k in ("second_sha256_differs", "second_version_differs", "library_sha256_differs"):
        if stamp[k]:
            book.finding("sealed_column", name, "%s on %d rows of predictions.csv (expected %r)" % (k, stamp[k], stamps.get(k[:-8])))
    out = {"counts": n, "status_pairs_library_second": by_pair, "T_text": t_text,
           "columns_second_sha256_second_version_library_sha256": dict(stamp, expected=stamps),
           "largest_relative_difference": largest["both"], "largest_orbit": largest_orbit["both"],
           "largest_per_form": {X: {"rel_diff": largest[X], "orbit": largest_orbit[X]} for X in FORMS},
           "orbits_beyond_T_text": beyond_ids, "orbits_on_which_one_code_alone_gives_a_radius": one_alone,
           "orbits_on_which_the_status_differs": differs,
           "orbits_on_which_both_codes_abstain_reason_and_case_side_by_side_not_judged": both_abstain,
           "deviation_more_than_5_percent_beyond_T_text": 20 * n["beyond_T_text"] > n["asked"],
           "largest_difference_of_cloud_quantities_text_directions_no_tolerance_registered":
               {q: ({"rel_diff": v[0], "orbit": v[1]} if v else None) for q, v in cloud_q.items()},
           "ids_and_order_of_the_three_files_agree": order_ok,
           "columns_of_predictions_csv_that_differ_from_this_count": col, "column_differences_examples": col_examples[:40],
           "orbits": rows}
    # the record of stage seal
    recs = last_seal_records(os.path.join(folder, "stages.jsonl"))
    seal_cmp = {"seal_records_in_stages_jsonl": len(recs)}
    if recs:
        info = recs[-1]["info"]
        sb, so, sl = info.get("second_beyond_T_text"), info.get("second_only_one_code"), info.get("largest_second_rel_diff")
        seal_cmp["stage_seal"] = {"second_beyond_T_text": sb, "second_only_one_code": so, "largest_second_rel_diff": sl,
                                  "second_status": info.get("second_status"), "prediction_kinds": info.get("prediction_kinds")}
        seal_cmp["formed_here"] = {"second_beyond_T_text": n["beyond_T_text"], "second_only_one_code": n["one_code_alone_gives_a_radius"],
                                   "largest_second_rel_diff": largest["both"]}
        ok = (sb == n["beyond_T_text"] and so == n["one_code_alone_gives_a_radius"]
              and ((sl is None and largest["both"] is None) or
                   (sl is not None and largest["both"] is not None and abs(float(sl) - largest["both"]) <= 1e-9)))
        seal_cmp["equal"] = ok
        seal_cmp["largest_is_the_same_double"] = same_double(num(sl), largest["both"])
        seal_cmp["all_seal_records_state_the_same_three_values"] = all(
            (r["info"].get("second_beyond_T_text"), r["info"].get("second_only_one_code"), r["info"].get("largest_second_rel_diff"))
            == (sb, so, sl) for r in recs)
        if not ok:
            book.finding("sealed_column", name, "the record of stage seal states second_beyond_T_text %r, second_only_one_code %r, "
                         "largest_second_rel_diff %r; formed here: %r, %r, %r"
                         % (sb, so, sl, n["beyond_T_text"], n["one_code_alone_gives_a_radius"], largest["both"]))
    else:
        seal_cmp["equal"] = None
        book.note(name, "stages.jsonl holds no record of stage seal with the three counts; they were compared with the columns of predictions.csv only")
    out["against_the_record_of_stage_seal"] = seal_cmp

    for ba in both_abstain:
        book.note(name, "orbit %s: both codes abstain; library reason %r, case of the second code %r (%r); the script does not judge "
                  "whether the reason and the case name the same case" % (ba["orbit"], ba["library_abstain_reason"], ba["second_case"], ba["second_note"]))
    for dd in differs:
        book.finding("status", name, "orbit %s: library %s, second code (text directions) %s (library reason %r; second case %r)"
                     % (dd["orbit"], dd["library"], dd["second_code"], dd["library_abstain_reason"], dd["second_case"]))
    for b in beyond_ids:
        book.finding("beyond_T_text", name, "orbit %s: relative difference %.6g between the two sealed files, beyond T_text = %g"
                     % (b["orbit"], b["rel_diff"], t_text))
    if out["deviation_more_than_5_percent_beyond_T_text"]:
        book.finding("beyond_T_text", name, "more than 5 %% of the orbits for which the second code was asked lie beyond T_text: "
                     "%d of %d (protocol 7.2 names this a deviation)" % (n["beyond_T_text"], n["asked"]))
    for k, v in col.items():
        if v and k != "second_rel_diff_not_the_same_double":
            book.finding("sealed_column", name, "column %s of predictions.csv differs from what this script forms on %d orbits" % (k, v))
    if col["second_rel_diff_not_the_same_double"] and not col["second_rel_diff_beyond_1e-9"]:
        book.note(name, "second_rel_diff of predictions.csv is not the same double as abs(P second / P library - 1) formed here on %d "
                  "orbits; no difference is above 1e-9" % col["second_rel_diff_not_the_same_double"])
    return out, sec_by


# --------------------------------------------------------------------------------------
# part (c2): the second code with its own directions
# --------------------------------------------------------------------------------------

FLAG_PAIRS = (("cap_binds_R", "flag_cap_R"), ("cap_binds_V", "flag_cap_V"), ("rho_geo_infinite", "flag_noline_R"),
              ("rho_res_infinite", "flag_noline_V"), ("ill_conditioned_R", "flag_ill_R"), ("ill_conditioned_V", "flag_ill_V"),
              ("definite_carrier_R", "flag_signdef_carrier"), ("carrier_R", "carrier_R"), ("carrier_V", "carrier_V"))


def cell_equal(a, b):
    a = "" if a is None else str(a).strip()
    b = "" if b is None else str(b).strip()
    if a == b:
        return True
    va, vb = num(a), num(b)
    return va is not None and vb is not None and va == vb


def part_c2_own(name, pred, sec_by, t_own, book):
    rows = []
    n = {"asked_with_a_row": 0, "library_and_own_directions_both_give_a_radius": 0, "own_directions_give_no_radius_and_the_library_does": 0,
         "own_directions_give_a_radius_and_the_library_does_not": 0, "beyond_T_own": 0,
         "beyond_T_own_form_R": 0, "beyond_T_own_form_V": 0}
    largest = {"both": None, "R": None, "V": None}
    largest_orbit = {"both": None, "R": None, "V": None}
    largest_vs_text = {"R": None, "V": None}
    all_d = {"R": [], "V": []}
    beyond_ids, missing = [], []
    flag_diff = {"text_directions": [], "own_directions": []}
    cloud_q = {"rho_geo": None, "rho_res": None, "E_perp": None}
    own_radii = {}
    for p in pred:
        oid = p["orbit_id"]
        s = sec_by.get(oid)
        if s is None:
            if is_one(p.get("linearly_stable")) and (p.get("twist_status") or "").strip() == "ok":
                # the second code was to be asked and has no row: no radius in the own-direction
                # evaluation (version 1 left the registered radii in place; part (c1) lists the orbit)
                own_radii[oid] = {X: None for X in FORMS}
            continue
        n["asked_with_a_row"] += 1
        lib = {X: radius(p.get("P_" + X)) for X in FORMS}
        own = {X: radius(s.get("P_%s_own" % X)) for X in FORMS}
        txt = {X: radius(s.get("P_%s_s1" % X)) for X in FORMS}
        own_radii[oid] = own
        row = {"orbit": oid, "role": p.get("role"), "cloud_case_own": s.get("cloud_case_own") or None}
        lib_gives = all(lib[X] is not None for X in FORMS)
        own_gives = all(own[X] is not None for X in FORMS)
        d = None
        for X in FORMS:
            row["P_%s_library" % X] = lib[X]
            row["P_%s_second_own_directions" % X] = own[X]
            dx = rel(own[X], lib[X]) if (lib[X] is not None and own[X] is not None) else None
            row["rel_diff_" + X] = dx
            row["rel_diff_%s_own_against_text_directions_of_the_second_code" % X] = (
                rel(own[X], txt[X]) if (own[X] is not None and txt[X] is not None) else None)
            if dx is not None:
                all_d[X].append(dx)
                d = dx if d is None else max(d, dx)
                if largest[X] is None or dx > largest[X]:
                    largest[X], largest_orbit[X] = dx, oid
                if dx > t_own:
                    n["beyond_T_own_form_" + X] += 1
            dv = row["rel_diff_%s_own_against_text_directions_of_the_second_code" % X]
            if dv is not None and (largest_vs_text[X] is None or dv > largest_vs_text[X][0]):
                largest_vs_text[X] = (dv, oid)
        row["rel_diff"] = d
        if lib_gives and own_gives:
            n["library_and_own_directions_both_give_a_radius"] += 1
        elif lib_gives and not own_gives:
            n["own_directions_give_no_radius_and_the_library_does"] += 1
            missing.append({"orbit": oid, "cloud_case_own": row["cloud_case_own"], "status_of_the_second_code": s.get("status")})
        elif own_gives and not lib_gives:
            n["own_directions_give_a_radius_and_the_library_does_not"] += 1
            missing.append({"orbit": oid, "library": p.get("prediction_kind"), "own_directions": "radius"})
        beyond = d is not None and d > t_own
        row["beyond_T_own"] = beyond
        if d is not None and (largest["both"] is None or d > largest["both"]):
            largest["both"], largest_orbit["both"] = d, oid
        if beyond:
            n["beyond_T_own"] += 1
            beyond_ids.append({"orbit": oid, "rel_diff": d, "rel_diff_R": row["rel_diff_R"], "rel_diff_V": row["rel_diff_V"],
                               "ill_conditioned_R": p.get("ill_conditioned_R"), "ill_conditioned_V": p.get("ill_conditioned_V")})
        for q in cloud_q:
            va, vb = num(p.get(q)), num(s.get(q + "_own"))
            if va is not None and vb is not None and math.isfinite(va) and math.isfinite(vb) and va != 0.0:
                dq = rel(vb, va)
                if cloud_q[q] is None or dq > cloud_q[q][0]:
                    cloud_q[q] = (dq, oid)
        if (s.get("status") or "").strip() == "radius" and (p.get("prediction_kind") or "").strip() == "radius":
            for tag, key in (("s1", "text_directions"), ("own", "own_directions")):
                if tag == "own" and not own_gives:
                    continue
                for a, b in FLAG_PAIRS:
                    if a in p and (b + "_" + tag) in s and not cell_equal(p.get(a), s.get(b + "_" + tag)):
                        flag_diff[key].append({"orbit": oid, "library_column": a, "library": p.get(a),
                                               "second_code_column": b + "_" + tag, "second_code": s.get(b + "_" + tag)})
        rows.append(row)
    out = {"counts": n, "T_own": t_own, "largest_relative_difference": largest["both"], "largest_orbit": largest_orbit["both"],
           "largest_per_form": {X: {"rel_diff": largest[X], "orbit": largest_orbit[X]} for X in FORMS},
           "median_per_form": {X: pct(all_d[X], 50.0) for X in FORMS},
           "percentile_99_per_form": {X: pct(all_d[X], 99.0) for X in FORMS},
           "largest_own_against_text_directions_of_the_second_code": {
               X: ({"rel_diff": largest_vs_text[X][0], "orbit": largest_vs_text[X][1]} if largest_vs_text[X] else None) for X in FORMS},
           "orbits_beyond_T_own": beyond_ids, "orbits_on_which_one_of_library_and_own_directions_alone_gives_a_radius": missing,
           "largest_difference_of_cloud_quantities_own_directions_no_tolerance_registered":
               {q: ({"rel_diff": v[0], "orbit": v[1]} if v else None) for q, v in cloud_q.items()},
           "flags_and_carrier_lines_that_differ_from_the_library": {
               "compared": [a for a, _ in FLAG_PAIRS], "text_directions": flag_diff["text_directions"],
               "own_directions": flag_diff["own_directions"]},
           "orbits": rows}
    for b in beyond_ids:
        book.finding("beyond_T_own", name, "orbit %s: relative difference %.6g between the library and the second code with its own "
                     "directions (form R %s, form V %s), beyond T_own = %g"
                     % (b["orbit"], b["rel_diff"], fmt_g(b["rel_diff_R"]), fmt_g(b["rel_diff_V"]), t_own))
    for m in missing:
        book.finding("status", name, "orbit %s: one of the library and the second code with its own directions alone gives a radius (%s)"
                     % (m["orbit"], json.dumps(m, sort_keys=True)))
    for fd in flag_diff["text_directions"]:
        book.finding("flag_text_directions", name, "orbit %s: %s is %r in the library and %s is %r in the second code (text directions)"
                     % (fd["orbit"], fd["library_column"], fd["library"], fd["second_code_column"], fd["second_code"]))
    if flag_diff["own_directions"]:
        book.note(name, "%d flags or carrier lines differ between the library and the cloud of own directions (listed in the JSON); "
                  "another cloud can carry another line, and no bar reads a flag" % len(flag_diff["own_directions"]))
    return out, own_radii


# --------------------------------------------------------------------------------------
# part (c2): the second code's own linear stability quantities
# --------------------------------------------------------------------------------------

def stability_job(args):
    """One orbit: the eigenvalues that the second code takes from its own return map, with
    functions of r4second.py only (read_inputs, read_K_m, j_matrix, phases, integrate_flow,
    mode_vectors, rotation12, resonance_lines, k_from_text).  No cloud is formed."""
    second_path, row = args
    import numpy as np
    S = sys.modules.get("r4second") or load_module("r4second", second_path)
    out = {"id": row.get("id")}
    try:
        inp = S.read_inputs(row)
        km = S.read_K_m(row)
        J = S.j_matrix(inp["masses"])
        t, _ = S.phases(inp["masses"], inp["x0"], inp["T"])
        _, Phi, _ = S.integrate_flow(inp["masses"], inp["x0"], np.concatenate([t, [inp["T"]]]))
        Phi_T = Phi[S.N_PHASE]
        MT, _, miss, signs, chosen = S.mode_vectors(Phi_T, inp["theta"], inp["omega"], J)
        lam = np.linalg.eigvals(MT)
        own, diff, modulus, gap = [], [], [], []
        for j in range(2):
            ang = math.atan2(chosen[j].imag, chosen[j].real) / (2.0 * math.pi)
            rep = ang + round(inp["omega"][j] - ang)        # the representative nearest to the stored angle
            own.append(rep)
            diff.append(abs(rep - inp["omega"][j]))
            modulus.append(abs(chosen[j]))
            target = complex(math.cos(2 * math.pi * inp["omega"][j]), math.sin(2 * math.pi * inp["omega"][j]))
            dist = sorted(float(x) for x in np.abs(lam - target))
            gap.append(dist[1])
        out.update(eig_miss=float(miss), krein=[int(signs[0]), int(signs[1])], omega_own=own, omega_stored=list(inp["omega"]),
                   omega_diff_turns=diff, modulus_minus_1=[m - 1.0 for m in modulus],
                   next_nearest_eigenvalue_distance=gap,
                   largest_abs_modulus_minus_1_of_all_12=float(np.max(np.abs(np.abs(lam) - 1.0))))
        try:                                # as r4second._k_check: an error in the check on K leaves K empty
            out["K_check"] = S.k_from_text(inp)
        except Exception as exc:
            out["K_check"] = None
            out["K_check_error"] = "%s: %s" % (type(exc).__name__, exc)
        if km is not None:
            out["on_line_own_angles"] = int(S.resonance_lines(own, km[0], km[1])[1])
            out["on_line_stored_angles"] = int(S.resonance_lines(inp["omega"], km[0], km[1])[1])
            out["K"], out["m"] = km[0], list(km[1])
    except Exception as exc:                # an abstention of read_inputs, case 6, an error of the integration
        out["error"] = "%s: %s" % (type(exc).__name__, exc)
    return out


def angle_scope(omega, n_periods, min_dist, min_turns):
    """Conditions 4 and 5 of protocol 4.1 from two angles in turns."""
    dist, turns = [], []
    for w in omega:
        f = w - math.floor(w)
        dist.append(min(f, abs(f - 0.5), 1.0 - f))
        turns.append(n_periods * min(f, 1.0 - f))
    return min(dist), min(turns), min(dist) >= min_dist, min(turns) >= min_turns


def tau_flat(tau):
    if isinstance(tau, list) and len(tau) == 2 and all(isinstance(r, list) for r in tau):
        return [tau[0][0], tau[0][1], tau[1][0], tau[1][1]]
    return list(tau) if isinstance(tau, list) else [None] * 4


def part_c2_stability(name, pred, sec_by, inp, cfg, calls, book):
    sc_cfg = cfg.get("scope") or {}
    min_dist = float(sc_cfg.get("min_angle_distance_from_0_and_half", 0.003))
    min_turns = float(sc_cfg.get("min_turns_in_horizon", 20))
    n_periods = float((cfg.get("neighbours") or {}).get("n_periods", 2000))
    inp_by = {r.get("id"): r for r in inp}
    rows = []
    n = {"orbits": 0, "handed_cells_compared": 0, "handed_cells_that_differ_from_predictions_csv": 0,
         "K_or_m_used_by_the_second_code_differs": 0, "krein_sign_differs_from_the_stored_sign": 0,
         "flag_krein_differs_of_the_second_code": 0, "library_sigma_equals_stored_is_0": 0,
         "K_text_check_differs_from_K": 0, "K_text_check_empty": 0, "n_on_line_differs_from_on_a_line": 0,
         "eig_miss_second_above_1e-4": 0, "eig_miss_library_above_1e-4": 0, "turning_points_differ": 0,
         "call_made": 0, "call_error": 0, "call_does_not_reproduce_the_sealed_columns": 0,
         "scope_flag_differs_with_own_angles": 0, "formula_of_this_script_does_not_give_the_sealed_scope_columns": 0,
         "K_of_the_call_differs_from_K": 0}
    mx = {"eig_miss_second": None, "eig_miss_library": None, "omega_diff_turns": None, "abs_modulus_minus_1": None,
          "angle_distance_min_diff": None, "turns_min_diff": None, "kappa_exact_rel_diff": None, "rho_S2_rel_diff": None,
          "smallest_next_nearest_eigenvalue_distance": None, "largest_abs_modulus_minus_1_of_all_12": None,
          "smallest_angle_distance_min_own": None, "smallest_turns_min_own": None}
    where = {}
    differ = []

    def upd(key, v, oid, smallest=False):
        if v is None or not math.isfinite(v):
            return
        if mx[key] is None or (v < mx[key] if smallest else v > mx[key]):
            mx[key], where[key] = v, oid

    for p in pred:
        oid = p["orbit_id"]
        s = sec_by.get(oid)
        if s is None:
            continue
        n["orbits"] += 1
        row = {"orbit": oid}
        what = []
        # the values handed to the second code against the columns of predictions.csv
        si = inp_by.get(oid)
        if si is not None:
            tw, orb = si.get("twist") or {}, si.get("orb") or {}
            om, sg, tf = tw.get("omega") or [None, None], tw.get("sigma") or [None, None], tau_flat(tw.get("tau"))
            mm = si.get("m") if isinstance(si.get("m"), list) else [None, None]
            ms = orb.get("masses") or [None, None, None]
            pairs = [("omega_1", om[0]), ("omega_2", om[1]), ("sigma_1", sg[0]), ("sigma_2", sg[1]),
                     ("tau_11", tf[0]), ("tau_12", tf[1]), ("tau_21", tf[2]), ("tau_22", tf[3]),
                     ("action_unit", tw.get("action_unit")), ("K", si.get("K")), ("m_1", mm[0]), ("m_2", mm[1]),
                     ("T", orb.get("period")), ("relative_rotation", orb.get("relative_rotation")),
                     ("m1", ms[0]), ("m2", ms[1]), ("m3", ms[2])]
            for colname, v in pairs:
                if colname not in p:
                    continue
                n["handed_cells_compared"] += 1
                if not same_double(num(p.get(colname)), num(v)):
                    n["handed_cells_that_differ_from_predictions_csv"] += 1
                    what.append("handed %s = %r, predictions.csv %r" % (colname, v, p.get(colname)))
        for a in ("K", "m_1", "m_2"):
            if not same_double(num(p.get(a)), num(s.get(a))) and (s.get("status") or "") == "radius":
                n["K_or_m_used_by_the_second_code_differs"] += 1
                what.append("%s used by the second code %r, predictions.csv %r" % (a, s.get(a), p.get(a)))
        # the second code's own quantities in the sealed file
        em_s, em_l = num(s.get("eig_miss")), num(p.get("eig_miss"))
        row.update(eig_miss_second=em_s, eig_miss_library=em_l)
        upd("eig_miss_second", em_s, oid)
        upd("eig_miss_library", em_l, oid)
        above_s = em_s is not None and em_s > EIG_MISS_MAX
        above_l = em_l is not None and em_l > EIG_MISS_MAX
        n["eig_miss_second_above_1e-4"] += 1 if above_s else 0
        n["eig_miss_library_above_1e-4"] += 1 if above_l else 0
        if above_s != above_l:
            what.append("eigenvalue miss above 1e-4 (case 4) in one code alone: second code %s, library %s" % (fmt_g(em_s, 3), fmt_g(em_l, 3)))
        elif above_s and (s.get("status") or "").strip() == "radius":
            what.append("eigenvalue miss of the second code %.3g above 1e-4 on a row with the status radius" % em_s)
        elif above_s:
            book.note(name, "orbit %s: the eigenvalue miss is above 1e-4 in both codes (second code %.3g, library %.3g)" % (oid, em_s, em_l))
        ks = [num(s.get("krein_map_1")), num(s.get("krein_map_2"))]
        ps = [num(p.get("sigma_1")), num(p.get("sigma_2"))]
        row.update(krein_second=ks, sigma_stored=ps)
        if ks[0] is not None and (ks != ps):
            n["krein_sign_differs_from_the_stored_sign"] += 1
            what.append("signs of the second code %r, stored signs %r" % (ks, ps))
        if is_one(s.get("flag_krein_differs")):
            n["flag_krein_differs_of_the_second_code"] += 1
        if "sigma_equals_stored" in p and num(p.get("sigma_equals_stored")) == 0.0:
            n["library_sigma_equals_stored_is_0"] += 1
            what.append("the library's sigma_equals_stored is 0")
        kc, kp = num(s.get("K_text_check")), num(p.get("K"))
        row.update(K_text_check=kc, K=kp, K_A=num(p.get("K_A")), K_B=num(p.get("K_B")), K_C=num(p.get("K_C")),
                   m=[num(p.get("m_1")), num(p.get("m_2"))], km_agree=p.get("km_agree"))
        if kc is None:
            n["K_text_check_empty"] += 1
        elif kp is not None and kc != kp:
            n["K_text_check_differs_from_K"] += 1
            what.append("K formed by the second code %r, K of predictions.csv %r" % (kc, kp))
        ol_s, ol_l = num(s.get("n_on_line")), num(p.get("on_a_line"))
        if ol_s is not None and ol_l is not None and (ol_s > 0) != (ol_l > 0):
            n["n_on_line_differs_from_on_a_line"] += 1
            what.append("n_on_line of the second code %r, on_a_line of the library %r" % (s.get("n_on_line"), p.get("on_a_line")))
        if "turning_points" in p and not same_double(num(p.get("turning_points")), num(s.get("turning_points"))) \
                and (s.get("status") or "") == "radius":
            n["turning_points_differ"] += 1
        for key, a, b in (("kappa_exact_rel_diff", "kappa_exact", "kappa_exact"), ("rho_S2_rel_diff", "rho_S2", "rho_S2")):
            va, vb = num(p.get(a)), num(s.get(b))
            if va is not None and vb is not None and math.isfinite(va) and math.isfinite(vb) and va != 0.0:
                upd(key, rel(vb, va), oid)
        # the further call
        c = calls.get(oid) if calls is not None else None
        if c is not None:
            n["call_made"] += 1
            if "error" in c:
                n["call_error"] += 1
                row["call_error"] = c["error"]
                if (s.get("status") or "").strip() == "radius":
                    what.append("the call for the own angles ended with %s" % c["error"])
                else:
                    book.note(name, "orbit %s: the second code gives no radius (status %s, case %s) and the call for the own angles "
                              "ended with %s" % (oid, s.get("status"), s.get("case"), c["error"]))
            else:
                row.update(omega_stored=c["omega_stored"], omega_own=c["omega_own"], omega_diff_turns=c["omega_diff_turns"],
                           modulus_minus_1=c["modulus_minus_1"], K_of_the_call=c["K_check"],
                           next_nearest_eigenvalue_distance=c["next_nearest_eigenvalue_distance"])
                upd("omega_diff_turns", max(c["omega_diff_turns"]), oid)
                upd("abs_modulus_minus_1", max(abs(v) for v in c["modulus_minus_1"]), oid)
                upd("smallest_next_nearest_eigenvalue_distance", min(c["next_nearest_eigenvalue_distance"]), oid, smallest=True)
                upd("largest_abs_modulus_minus_1_of_all_12", c["largest_abs_modulus_minus_1_of_all_12"], oid)
                if em_s is not None and (abs(c["eig_miss"] - em_s) > 1e-9 * max(em_s, 1e-300) + 1e-13 or
                                         [float(v) for v in c["krein"]] != ks or (kc is not None and c["K_check"] != kc)):
                    n["call_does_not_reproduce_the_sealed_columns"] += 1
                    what.append("the call gives eig_miss %r, signs %r, K %r; the sealed file holds %r, %r, %r"
                                % (c["eig_miss"], c["krein"], c["K_check"], em_s, ks, kc))
                row["call_eig_miss_is_the_same_double_as_the_sealed_column"] = (em_s == c["eig_miss"])
                if kp is not None and c["K_check"] != kp:
                    n["K_of_the_call_differs_from_K"] += 1
                # scope conditions 3, 4, 5 with the own angles
                d_own, t_own_, c4, c5 = angle_scope(c["omega_own"], n_periods, min_dist, min_turns)
                d_st, t_st, c4s, c5s = angle_scope(c["omega_stored"], n_periods, min_dist, min_turns)
                c3 = (c.get("on_line_own_angles") == 0) if "on_line_own_angles" in c else None
                row.update(angle_distance_min_own=d_own, turns_min_own=t_own_, scope_angle_margin_own=c4, scope_turns_own=c5,
                           scope_off_line_own=c3)
                upd("smallest_angle_distance_min_own", d_own, oid, smallest=True)
                upd("smallest_turns_min_own", t_own_, oid, smallest=True)
                pa, pt = num(p.get("angle_distance_min")), num(p.get("turns_min"))
                if pa is not None:
                    upd("angle_distance_min_diff", abs(d_own - pa), oid)
                    if abs(d_st - pa) > 1e-12:
                        n["formula_of_this_script_does_not_give_the_sealed_scope_columns"] += 1
                if pt is not None:
                    upd("turns_min_diff", abs(t_own_ - pt), oid)
                    if abs(t_st - pt) > 1e-9:
                        n["formula_of_this_script_does_not_give_the_sealed_scope_columns"] += 1
                flags = [("scope_angle_margin", c4), ("scope_turns", c5)]
                if c3 is not None:
                    flags.append(("scope_off_line", c3))
                for colname, mine in flags:
                    if colname in p and num(p.get(colname)) is not None and is_one(p.get(colname)) != bool(mine):
                        n["scope_flag_differs_with_own_angles"] += 1
                        what.append("%s is %r in predictions.csv and %r with the own angles of the second code"
                                    % (colname, p.get(colname), mine))
        if what:
            differ.append({"orbit": oid, "what": what})
        rows.append(row)
    out = {"counts": n, "largest": {k: ({"value": v, "orbit": where.get(k)} if v is not None else None) for k, v in mx.items()},
           "orbits_that_differ_in_a_sign_K_a_scope_flag_or_a_case": differ, "orbits": rows,
           "scope_constants": {"min_angle_distance_from_0_and_half": min_dist, "min_turns_in_horizon": min_turns, "n_periods": n_periods}}
    for dd in differ:
        book.finding("stability", name, "orbit %s: %s" % (dd["orbit"], "; ".join(dd["what"])))
    if n["formula_of_this_script_does_not_give_the_sealed_scope_columns"]:
        book.note(name, "the formulas of this script for angle_distance_min and turns_min, with the stored angles, do not give the "
                  "sealed columns on %d cells; the comparison of those two columns with the own angles is then not a comparison of codes"
                  % n["formula_of_this_script_does_not_give_the_sealed_scope_columns"])
    if n["K_text_check_empty"]:
        book.note(name, "K_text_check of the second code is empty on %d orbits" % n["K_text_check_empty"])
    if n["turning_points_differ"]:
        book.note(name, "the count of turning points differs between the two codes on %d orbits" % n["turning_points_differ"])
    return out


# --------------------------------------------------------------------------------------
# part (c2), added in version 4: the selected orbits for which the second code was not asked
# --------------------------------------------------------------------------------------

def multiplier_job(args):
    """One selected orbit without a row of the second code: the eigenvalues of the second code's
    own return map.  The flow matrix over one period is that of r4second.integrate_flow; the
    return map is formed as line 358 of r4second.py forms it inside mode_vectors,
    rotation12(-theta) @ Phi_T (mode_vectors itself cannot be called: it needs two stored
    angles, and a linearly unstable orbit has none).  No cloud is formed and no stored angle,
    sign, label or multiplier is read."""
    second_path, oid, orb = args
    import numpy as np
    S = sys.modules.get("r4second") or load_module("r4second", second_path)
    out = {"id": oid}
    try:
        masses = np.array(orb["masses"], float)
        x0 = np.array(orb["state0"], float)
        T = float(orb["period"])
        _, Phi, _ = S.integrate_flow(masses, x0, np.array([0.0, T]))
        lam = np.linalg.eigvals(S.rotation12(-float(orb["relative_rotation"])) @ Phi[-1])
        mod = sorted(float(v) for v in np.abs(lam))
        if not all(math.isfinite(v) for v in mod):
            raise ValueError("an eigenvalue modulus is not finite")
        out["largest_modulus"] = mod[-1]
        out["smallest_modulus"] = mod[0]
        out["moduli_of_all_12"] = mod
    except Exception as exc:
        out["error"] = "%s: %s" % (type(exc).__name__, exc)
    return out


def w_bin(v, edges):
    """Bin of the W sentence (protocol 9.4): the first two edges belong to the bin that begins
    with them, and the last edge to the bin that ends with it."""
    if v < edges[0]:
        return "below %g" % edges[0]
    if v < edges[1]:
        return "%g to %g" % (edges[0], edges[1])
    if v <= edges[2]:
        return "%g to %g" % (edges[1], edges[2])
    return "above %g" % edges[2]


def part_c2_not_asked(name, folder, pred, sec_by, cfg, book):
    """The second code's own linear stability quantity for the selected orbits for which it was
    not asked: the largest eigenvalue modulus of its own return map, beside the column mu.  No
    tolerance is registered for the difference of the two.  A finding is written when the call
    ends with an error, when the two values fall into different bins of the W sentence, or when
    the second code's largest modulus is not more than 1e-4 above 1 (the distance within which
    the rule text, case 4, lets an eigenvalue belong to a point of the unit circle)."""
    edges = [float(v) for v in (cfg.get("bars") or {}).get("W_multiplier_bins", [1.01, 1.1, 2.0])]
    todo = [p for p in pred if p["orbit_id"] not in sec_by and (p.get("prediction_kind") or "").strip() == "not_regular"]
    out = {"orbits_not_asked": len(todo), "with_a_multiplier_of_the_second_code": 0, "bin_differs": 0,
           "not_more_than_1e-4_above_1": 0, "errors": 0, "handed_cells_compared": 0, "handed_cells_that_differ": 0,
           "largest_relative_difference": None, "largest_orbit": None,
           "smallest_multiplier_of_the_second_code": None, "smallest_orbit": None,
           "largest_multiplier_of_the_second_code": None, "W_multiplier_bins": edges,
           "orbits_by_bin_mu": {}, "orbits_by_bin_second_code": {}, "prep_jsonl_sha256": None, "orbits": []}
    if not todo:
        return out
    prep_path = os.path.join(folder, "prep.jsonl")
    if not os.path.exists(prep_path):
        book.finding("file", name, "prep.jsonl is missing; the %d selected orbits for which the second code was not asked have no "
                     "linear stability quantity of the second code" % len(todo))
        return out
    out["prep_jsonl_sha256"] = sha256_file(prep_path)
    prep = {r.get("id"): r for r in read_jsonl(prep_path)}
    for p in todo:
        oid = p["orbit_id"]
        orb = (prep.get(oid) or {}).get("orb")
        mu = num(p.get("mu"))
        row = {"orbit": oid, "role": p.get("role"), "verdict": p.get("verdict"), "mu_of_predictions_csv": mu}
        if isinstance(orb, dict):
            ms = orb.get("masses") if isinstance(orb.get("masses"), list) and len(orb.get("masses")) == 3 else [None, None, None]
            for colname, v in (("T", orb.get("period")), ("relative_rotation", orb.get("relative_rotation")),
                               ("m1", ms[0]), ("m2", ms[1]), ("m3", ms[2])):
                if colname not in p:
                    continue
                out["handed_cells_compared"] += 1
                if not same_double(num(p.get(colname)), num(v)):
                    out["handed_cells_that_differ"] += 1
                    book.finding("file", name, "orbit %s (not asked): %s is %r in the orb entry of prep.jsonl and %r in predictions.csv"
                                 % (oid, colname, v, p.get(colname)))
            res = multiplier_job((SECOND_PATH, oid, orb))
        else:
            res = {"error": "no orb entry in prep.jsonl"}
        if "error" in res:
            out["errors"] += 1
            row["error"] = res["error"]
            book.finding("stability", name, "orbit %s (not asked): no multiplier of the second code's return map: %s" % (oid, res["error"]))
        else:
            lm = res["largest_modulus"]
            out["with_a_multiplier_of_the_second_code"] += 1
            row.update(largest_modulus_second_code=lm, smallest_modulus_second_code=res["smallest_modulus"],
                       moduli_of_all_12_second_code=res["moduli_of_all_12"], bin_second_code=w_bin(lm, edges))
            out["orbits_by_bin_second_code"][row["bin_second_code"]] = out["orbits_by_bin_second_code"].get(row["bin_second_code"], 0) + 1
            if out["smallest_multiplier_of_the_second_code"] is None or lm < out["smallest_multiplier_of_the_second_code"]:
                out["smallest_multiplier_of_the_second_code"], out["smallest_orbit"] = lm, oid
            if out["largest_multiplier_of_the_second_code"] is None or lm > out["largest_multiplier_of_the_second_code"]:
                out["largest_multiplier_of_the_second_code"] = lm
            if mu is not None and math.isfinite(mu) and mu > 0.0:
                d = rel(lm, mu)
                row["rel_diff"] = d
                row["bin_mu"] = w_bin(mu, edges)
                out["orbits_by_bin_mu"][row["bin_mu"]] = out["orbits_by_bin_mu"].get(row["bin_mu"], 0) + 1
                if out["largest_relative_difference"] is None or d > out["largest_relative_difference"]:
                    out["largest_relative_difference"], out["largest_orbit"] = d, oid
                if row["bin_second_code"] != row["bin_mu"]:
                    out["bin_differs"] += 1
                    book.finding("stability", name, "orbit %s (not asked): the largest multiplier modulus is %r in predictions.csv (bin %s) "
                                 "and %r in the second code's return map (bin %s)" % (oid, mu, row["bin_mu"], lm, row["bin_second_code"]))
            else:
                book.finding("stability", name, "orbit %s (not asked): the column mu of predictions.csv holds no positive finite number (%r); "
                             "the second code's return map gives %r" % (oid, p.get("mu"), lm))
            if not lm - 1.0 > EIG_MISS_MAX:
                out["not_more_than_1e-4_above_1"] += 1
                book.finding("stability", name, "orbit %s is linearly unstable in predictions.csv (mu %r) and the largest modulus of "
                             "the second code's return map is %r, not more than 1e-4 above 1" % (oid, mu, lm))
        out["orbits"].append(row)
    return out


def run_stability_calls(sets_inp, workers):
    jobs = []
    for name, inp in sets_inp.items():
        for row in inp:
            jobs.append((name, row))
    res = {name: {} for name in sets_inp}
    args = [(SECOND_PATH, row) for _, row in jobs]
    if workers <= 1 or len(args) < 2:
        outs = [stability_job(a) for a in args]
    else:
        import multiprocessing as mp
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(workers, mp_context=mp.get_context("spawn")) as pool:
            outs = list(pool.map(stability_job, args, chunksize=4))
    for (name, row), o in zip(jobs, outs):
        res[name][row.get("id")] = o
    return res


# --------------------------------------------------------------------------------------
# an optional run of the second code on the sealed input (a check of the sealed file)
# --------------------------------------------------------------------------------------

def rerun_second(name, folder, outdir, workers, seal, book):
    out_csv = os.path.join(outdir, "%s_second_code_rerun.csv" % name)
    console = os.path.join(outdir, "%s_second_code_rerun.console.txt" % name)
    cmd = [sys.executable, "-B", SECOND_PATH, "--input", os.path.join(folder, "second_input.jsonl"),
           "--output", out_csv, "--workers", str(max(1, workers - 1)), "--no-timing"]
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env.pop("RFI_UNSEAL_LOCKBOX", None)
    t0 = time.time()
    with open(console, "w") as fo:
        fo.write("# parts_c_d.py, a run of the second code on the sealed second_input.jsonl of set %s; %s\n# command: %s\n"
                 % (name, AFTER, " ".join(cmd)))
        fo.flush()
        rc_ = subprocess.call(cmd, stdout=fo, stderr=subprocess.STDOUT, env=env, cwd=CAMPAIGN)
        fo.write("# exit code %d, wall seconds %.1f\n" % (rc_, time.time() - t0))
    res = {"command": cmd, "exit_code": rc_, "wall_seconds": time.time() - t0, "output": out_csv, "console": console}
    if rc_ != 0 or not os.path.exists(out_csv):
        book.finding("rerun", name, "the run of the second code on the sealed input ended with exit code %d" % rc_)
        return res
    sha_new = sha256_file(out_csv)
    sha_old = sha256_file(os.path.join(folder, "second_code.csv"))
    res.update(sha256_of_the_new_table=sha_new, sha256_of_the_sealed_table=sha_old, same_bytes=sha_new == sha_old,
               line_5_of_the_seal=seal.get("second_code.csv"))
    if sha_new != sha_old:
        a, b = read_csv(out_csv), read_csv(os.path.join(folder, "second_code.csv"))
        cells = 0
        worst = None
        if len(a) == len(b):
            for ra, rb in zip(a, b):
                for k in rb:
                    if k.startswith("cpu_"):
                        continue
                    if (ra.get(k) or "") != (rb.get(k) or ""):
                        cells += 1
                        va, vb = num(ra.get(k)), num(rb.get(k))
                        if va is not None and vb is not None and vb != 0.0 and math.isfinite(va) and math.isfinite(vb):
                            dq = rel(va, vb)
                            if worst is None or dq > worst[0]:
                                worst = (dq, rb.get("id"), k)
        res.update(rows_new=len(a), rows_sealed=len(b), cells_that_differ_as_text=cells,
                   largest_relative_difference_of_a_cell=worst)
        book.finding("rerun", name, "a new run of the second code on the sealed input does not give the bytes of the sealed "
                     "second_code.csv (%d cells differ as text; largest relative difference %r)" % (cells, worst))
    return res


# --------------------------------------------------------------------------------------
# part (d): every bar again, through the functions of the first pass
# --------------------------------------------------------------------------------------

class Substitution:
    """Replaces recompute.eval_radii for the time of one call of recompute.analyse_set.

    mode 'registered':  the five evaluations of protocol 7.1, as recompute.py forms them;
    mode 'own_alone':   the own-direction radius of the second code in all five places, so that
                        every bar reads one evaluation (five equal evaluations decide as one);
    mode 'own_as_2':    the own-direction radius in the place of evaluation 2, the other four stay.
    An orbit for which the second code is not asked (a linearly unstable orbit) keeps what
    recompute.py gives it.  An orbit for which it was to be asked and that has no row, or no
    own-direction radius, has no radius in the own-direction evaluation."""

    def __init__(self, rc):
        self.rc = rc
        self.original = rc.eval_radii
        self.mode = "registered"
        self.own = {}
        self.kept = 0

    def __call__(self, row, form, t_own):
        five = self.original(row, form, t_own)
        if self.mode == "registered":
            return five
        own = self.own.get(row.get("orbit_id"))
        if own is None:
            if any(v is not None for v in five):
                self.kept += 1
            return five
        if self.mode == "own_alone":
            return [own[form]] * 5
        if self.mode == "own_as_2":
            return [five[0], own[form], five[2], five[3], five[4]]
        raise ValueError(self.mode)


CONTROL_WORD = {"control as expected": "met", "control not as expected": "not met", "control not decided": "not decided",
                "uninformative": "uninformative"}


def fnorm(x):
    """A number of a JSON file of either program: infinities may stand as text."""
    if isinstance(x, str):
        t = x.strip().lower()
        if t in ("inf", "+inf", "infinity"):
            return float("inf")
        if t in ("-inf", "-infinity"):
            return float("-inf")
        return x
    return x


def view_recompute(res, plays, first_only=False):
    """The bars of one output of recompute.analyse_set in one flat layout."""
    v = {"bars": {}, "words": {}}
    if not res.get("run"):
        return v
    verdict_set = plays in ("N1", "N2", "N3")

    def cut(evals):
        return evals[:1] if first_only else evals

    for X in FORMS:
        f = res["forms"][X]
        t1 = f["T1"]
        v["bars"]["T1/" + X] = {
            "read": verdict_set, "word": t1["word"],
            "evaluations": cut([{"stat": {"m_low": e["m_low"], "m_high": e["m_high"]}, "outcome": e["outcome"],
                                 "five_percent_rule": e["five_percent_rule"]["holds"],
                                 "without_a_finite_radius": e["five_percent_rule"]["without_finite_radius"],
                                 "of": e["five_percent_rule"]["of"]} for e in t1["evaluations"]])}
        t2 = f["T2"]
        v["bars"]["T2/" + X] = {
            "read": verdict_set and t2["read"] == "first form", "word": t2["word"], "reason": t2["reason"],
            "evaluations": cut([{"stat": {"difference": e["difference"]}, "outcome": "meets" if e["meets"] else "does not meet"}
                                for e in t2["evaluations"]])}
        if "T3" in f:
            t3 = f["T3"]
            v["bars"]["T3/" + X] = {
                "read": verdict_set and t3["word"] not in ("could not be tested", "not read"), "word": t3["word"],
                "evaluations": cut([{"stat": {"difference": e["difference"]}, "outcome": e["word"]} for e in t3["evaluations"]])}
        if verdict_set:
            v["words"]["T1 word, form " + X] = t1["word"]
            v["words"]["T2 word, form " + X] = t2["word"]
            if "T3" in f:
                v["words"]["T3 word, form " + X] = f["T3"]["word"]
            v["words"]["word of form " + X] = f.get("word")
            v["words"]["class of form " + X] = f.get("class")
            c3 = (res["uninformative"].get("condition_3") or {}).get(X)
            v["words"]["uninformative condition 3, form " + X] = c3
    v["words"]["uninformative condition 1"] = res["uninformative"]["condition_1"]["holds"]
    v["words"]["uninformative condition 2"] = res["uninformative"]["condition_2"]["holds"]
    v["words"]["W word (reads no predicted radius)"] = res["W"]["word"]
    if "C" in res:
        c = res["C"]
        v["bars"]["C"] = {"read": True, "word": c["word"],
                          "evaluations": cut([{"stat": {"difference": e["difference"]}, "outcome": "meets" if e["meets"] else "does not meet"}
                                              for e in c["evaluations"]])}
        v["words"]["C word"] = c["word"]
    if "control" in res:
        for X in FORMS:
            c = res["control"][X]
            v["bars"]["K/" + X] = {"read": True, "word": CONTROL_WORD.get(c["word"], c["word"]),
                                   "evaluations": cut([{"stat": {"median_x": e["median_x"]},
                                                        "outcome": "meets" if e["meets"] else "does not meet",
                                                        "five_percent_rule": e["five_percent_rule"]["holds"]}
                                                       for e in c["evaluations"]])}
            v["words"]["control word, form " + X] = CONTROL_WORD.get(c["word"], c["word"])
    return v


def view_pipeline(pa, plays):
    """The same layout from analysis/r4_analysis_<set>.json of the pipeline (INTERFACE.md 6.3)."""
    v = {"bars": {}, "words": {}}
    verdict_set = plays in ("N1", "N2", "N3")
    forms = pa.get("forms")
    no_verdict_forms = (pa.get("no_verdict") or {}).get("T1_T2_of_the_forms") if forms is None else None
    for X in FORMS:
        f = (forms or no_verdict_forms or {}).get(X)
        if f is None:
            continue
        t1 = f.get("T1")
        if t1:
            v["bars"]["T1/" + X] = {
                "read": verdict_set and forms is not None, "word": t1.get("word"),
                "evaluations": [{"stat": {"m_low": fnorm(e.get("m_low")), "m_high": fnorm(e.get("m_high"))},
                                 "outcome": e.get("outcome"), "five_percent_rule": e.get("five_percent_rule"),
                                 "without_a_finite_radius": e.get("without_a_finite_radius"),
                                 "of": e.get("five_percent_denominator")} for e in t1.get("evaluations", [])]}
        t2 = f.get("T2")
        if t2:
            v["bars"]["T2/" + X] = {
                "read": verdict_set and forms is not None and t2.get("read") == "first form", "word": t2.get("word"),
                "reason": t2.get("reason"),
                "evaluations": [{"stat": {"difference": fnorm(e.get("difference"))}, "outcome": "meets" if e.get("met") else "does not meet"}
                                for e in t2.get("evaluations", [])]}
        t3 = f.get("T3")
        if t3:
            v["bars"]["T3/" + X] = {
                "read": verdict_set and forms is not None and t3.get("word") not in ("could not be tested", "not read"),
                "word": t3.get("word"),
                "evaluations": [{"stat": {"difference": fnorm(e.get("difference"))},
                                 "outcome": "not read" if e.get("word") is None else e.get("word")}
                                for e in t3.get("evaluations", [])]}
        if verdict_set and forms is not None:
            v["words"]["T1 word, form " + X] = (t1 or {}).get("word")
            v["words"]["T2 word, form " + X] = (t2 or {}).get("word")
            if t3:
                v["words"]["T3 word, form " + X] = t3.get("word")
            w = f.get("word")
            if w == "size and order" and f.get("t3_with_the_word"):
                w = "size and order, " + f["t3_with_the_word"]
            v["words"]["word of form " + X] = w
            v["words"]["class of form " + X] = f.get("class")
            v["words"]["uninformative condition 3, form " + X] = ((pa.get("uninformative") or {}).get("condition_3") or {}).get(X)
    un = pa.get("uninformative") or {}
    v["words"]["uninformative condition 1"] = un.get("condition_1")
    v["words"]["uninformative condition 2"] = un.get("condition_2")
    v["words"]["W word (reads no predicted radius)"] = (pa.get("W") or {}).get("word")
    if "C" in pa:
        c = pa["C"]
        v["bars"]["C"] = {"read": True, "word": c.get("word"),
                          "evaluations": [{"stat": {"difference": fnorm(e.get("difference"))}, "outcome": "meets" if e.get("met") else "does not meet"}
                                          for e in c.get("evaluations", [])]}
        v["words"]["C word"] = c.get("word")
    if "control" in pa:
        for X in FORMS:
            c = pa["control"][X]
            v["bars"]["K/" + X] = {"read": True, "word": c.get("word"),
                                   "evaluations": [{"stat": {"median_x": fnorm(e.get("median_x"))},
                                                    "outcome": "meets" if e.get("met") else "does not meet",
                                                    "five_percent_rule": e.get("five_percent_rule")}
                                                   for e in c.get("evaluations", [])]}
            v["words"]["control word, form " + X] = c.get("word")
    return v


def numbers_equal(a, b):
    a, b = fnorm(a), fnorm(b)
    if a is None or b is None:
        return a is None and b is None
    if isinstance(a, str) or isinstance(b, str):
        return a == b
    if isinstance(a, bool) or isinstance(b, bool):
        return a == b
    a, b = float(a), float(b)
    if math.isinf(a) or math.isinf(b):
        return a == b
    return abs(a - b) <= 1e-9 * max(abs(a), abs(b)) + 1e-12


def compare_views(reg_here, reg_pipe):
    """The registered analysis formed here through recompute.py against the pipeline's file."""
    diffs = []
    n = 0
    for key, bp in reg_pipe["bars"].items():
        bh = reg_here["bars"].get(key)
        if bh is None:
            diffs.append("%s: in the pipeline's file and not formed here" % key)
            continue
        n += 1
        if bp["word"] != bh["word"]:
            diffs.append("%s word: pipeline %r, formed here %r" % (key, bp["word"], bh["word"]))
        if len(bp["evaluations"]) != len(bh["evaluations"]):
            if bp["evaluations"] or bh["word"] != "could not be tested":
                diffs.append("%s: %d evaluations in the pipeline's file, %d formed here" % (key, len(bp["evaluations"]), len(bh["evaluations"])))
            continue
        for i, (ep, eh) in enumerate(zip(bp["evaluations"], bh["evaluations"])):
            for st in ep["stat"]:
                n += 1
                if not numbers_equal(ep["stat"][st], eh["stat"].get(st)):
                    diffs.append("%s evaluation %d %s: pipeline %r, formed here %r" % (key, i + 1, st, ep["stat"][st], eh["stat"].get(st)))
            n += 1
            if ep["outcome"] != eh["outcome"]:
                diffs.append("%s evaluation %d outcome: pipeline %r, formed here %r" % (key, i + 1, ep["outcome"], eh["outcome"]))
    for key, wp in reg_pipe["words"].items():
        if key not in reg_here["words"]:
            continue
        n += 1
        if wp != reg_here["words"][key]:
            diffs.append("%s: pipeline %r, formed here %r" % (key, wp, reg_here["words"][key]))
    return n, diffs


DECIDED = {"T1": ("met", "not met"), "T2": ("met", "not met"), "T3": ("ahead", "level", "behind"),
           "C": ("met", "not met"), "K": ("met", "not met")}


def registered_side(kind, word):
    """The outcome that every one of the five registered evaluations has when the bar is decided."""
    if kind in ("T1", "T3"):
        return word
    return "meets" if word == "met" else "does not meet"


def stat_text(stat):
    return " / ".join(fmt_s(stat[k]) for k in stat)


def part_d_set(name, plays, reg_pipe, reg_here, own_alone, own_as_2, book):
    """Rows of one set: every bar with the registered five evaluations beside the own-direction radii."""
    reg = reg_pipe if reg_pipe is not None else reg_here
    rows, other_side, undecided, words_a, words_b = [], [], [], [], []
    for key in sorted(reg_here["bars"].keys()):
        kind = key.split("/")[0]
        br = reg["bars"].get(key) or reg_here["bars"][key]
        ba = own_alone["bars"].get(key)
        bb = own_as_2["bars"].get(key)
        if ba is None or bb is None:
            continue
        ea = ba["evaluations"][0] if ba["evaluations"] else None
        row = {"bar": key, "read_for_a_verdict_on_this_set": bool(br["read"]),
               "statistic": list((ea or {}).get("stat", {}).keys()) or list((br["evaluations"][0]["stat"].keys() if br["evaluations"] else [])),
               "registered_evaluations": [e["stat"] for e in br["evaluations"]],
               "registered_outcomes": [e["outcome"] for e in br["evaluations"]],
               "registered_word": br["word"],
               "own_directions_statistic": ea["stat"] if ea else None,
               "own_directions_outcome": ea["outcome"] if ea else None,
               "word_with_the_own_direction_radii_alone": ba["word"],
               "word_with_the_own_direction_radii_in_the_place_of_evaluation_2": bb["word"],
               "outcome_of_evaluation_2_with_the_own_direction_radii":
                   (bb["evaluations"][1]["outcome"] if len(bb["evaluations"]) > 1 else None)}
        if kind in ("T1", "K"):
            row["five_percent_rule_registered"] = [e.get("five_percent_rule") for e in br["evaluations"]]
            row["five_percent_rule_own_directions"] = ea.get("five_percent_rule") if ea else None
        # is the statistic of the own-direction radii inside the range of the five registered evaluations
        if ea and br["evaluations"]:
            ins = {}
            for st, val in ea["stat"].items():
                vals = [fnorm(e["stat"].get(st)) for e in br["evaluations"]]
                vals = [x for x in vals if isinstance(x, (int, float)) and not isinstance(x, bool)]
                if isinstance(val, (int, float)) and vals:
                    ins[st] = bool(min(vals) <= val <= max(vals))
                else:
                    ins[st] = None
            row["own_statistic_inside_the_range_of_the_five_registered"] = ins
        if br["read"] and ea is not None:
            if br["word"] in DECIDED[kind]:
                side = registered_side(kind, br["word"])
                row["decided_in_the_registered_analysis"] = True
                row["own_directions_on_the_registered_side"] = ea["outcome"] == side
                if ea["outcome"] != side:
                    t3_clause = ""
                    if kind == "T3":
                        X_ = key.split("/")[1]
                        w1 = reg["words"].get("T1 word, form " + X_, reg_here["words"].get("T1 word, form " + X_))
                        w2 = reg["words"].get("T2 word, form " + X_, reg_here["words"].get("T2 word, form " + X_))
                        t3_clause = ("; the registered T1 word of this form on this set is %r and its T2 word %r, and by the table of protocol 9.1 "
                                     "the T3 word enters the word of a form only when T1 and T2 are both met" % (w1, w2))
                    other_side.append({"bar": key, "registered_word": br["word"], "registered_side": side, "t3_clause": t3_clause,
                                       "five_percent_rule_holds_with_the_own_direction_radii": bool(ea.get("five_percent_rule")),
                                       "own_directions_outcome": ea["outcome"], "own_directions_statistic": ea["stat"],
                                       "registered_statistics": [e["stat"] for e in br["evaluations"]]})
            else:
                row["decided_in_the_registered_analysis"] = False
                undecided.append({"bar": key, "registered_word": br["word"], "registered_outcomes": row["registered_outcomes"],
                                  "own_directions_outcome": ea["outcome"], "own_directions_statistic": ea["stat"]})
        rows.append(row)
    for key in sorted(reg_here["words"].keys()):
        wr = reg["words"].get(key, reg_here["words"][key])
        wa, wb = own_alone["words"].get(key), own_as_2["words"].get(key)
        if wa != wr:
            words_a.append({"what": key, "registered": wr, "own_direction_radii_alone": wa})
        if wb != wr:
            words_b.append({"what": key, "registered": wr, "own_direction_radii_in_the_place_of_evaluation_2": wb})
    for o in other_side:
        book.finding("bar_side", name, "%s is decided in the registered analysis (%s) and the own-direction radii give the outcome "
                     "'%s' (statistic %s%s)%s" % (o["bar"], o["registered_word"], o["own_directions_outcome"], stat_text(o["own_directions_statistic"]),
                                                 "; the 5 % rule holds in that evaluation, and it is read first"
                                                 if o["five_percent_rule_holds_with_the_own_direction_radii"] else "", o["t3_clause"]))
    for w in words_a:
        book.finding("word_own_alone", name, "%s: registered %r, with the own-direction radii alone %r"
                     % (w["what"], w["registered"], w["own_direction_radii_alone"]))
    for w in words_b:
        book.finding("word_own_as_evaluation_2", name, "%s: registered %r, with the own-direction radii in the place of evaluation 2 %r"
                     % (w["what"], w["registered"], w["own_direction_radii_in_the_place_of_evaluation_2"]))
    return {"rows": rows, "decided_bars_that_the_own_direction_radii_put_on_the_other_side": other_side,
            "bars_not_decided_in_the_registered_analysis_with_the_outcome_of_the_own_direction_radii": undecided,
            "words_that_change_with_the_own_direction_radii_alone": words_a,
            "words_that_change_with_the_own_direction_radii_in_the_place_of_evaluation_2": words_b}


def conclusion_words(c):
    """Pattern, mark, combination, named rule, control clause from an output of recompute.conclude."""
    w = {}
    for X in FORMS:
        w["pattern of form " + X] = c["patterns"][X]["letter"]
        w["mark reached, form " + X] = c["mark"][X]["reached"]
        w["control clause word, form " + X] = c["control_clauses"][X]["control_word"]
    w["combination"] = c["combination"]["case"]
    w["named rule"] = c["named_rule"]
    return w


def conclusion_words_pipeline(pc):
    w = {}
    for X in FORMS:
        w["pattern of form " + X] = ((pc.get("patterns") or {}).get(X) or {}).get("letter")
        w["mark reached, form " + X] = ((pc.get("mark") or {}).get(X) or {}).get("reached")
        w["control clause word, form " + X] = ((pc.get("control_clauses") or {}).get(X) or {}).get("control_word")
    w["combination"] = (pc.get("combination") or {}).get("case")
    w["named rule"] = pc.get("named_rule")
    return w


# --------------------------------------------------------------------------------------
# the report
# --------------------------------------------------------------------------------------

def fmt_g(x, digits=4):
    if x is None:
        return "no value"
    if isinstance(x, bool):
        return "yes" if x else "no"
    if isinstance(x, str):
        return x
    if isinstance(x, int):
        return "%d" % x
    if math.isinf(x):
        return "+inf" if x > 0 else "-inf"
    return "%.*g" % (digits, x)


def fmt_s(x):
    """A bar statistic: six decimals and a sign."""
    x = fnorm(x)
    if x is None:
        return "no value"
    if isinstance(x, str):
        return x
    if math.isinf(x):
        return "+inf" if x > 0 else "-inf"
    return "%+.6f" % x


def fmt_pct(x):
    return "no value" if x is None else "%.4f %%" % (100.0 * x)


def write_report(path, mark, meta, sets_out, concl, book, readings):
    L = []
    if mark:
        L.append(mark)
        L.append("")
    L.append("# Parts (c) and (d) of the independent recomputation of round 4 (protocol 13.5)")
    L.append("")
    L.append("Written by `experiments/141_round4_recompute/parts_c_d.py` (%s) on %s UTC. **This computation was %s.** "
             "Paths are relative to the campaign folder." % (VERSION, meta["written"], AFTER))
    L.append("")
    L.append("Run folder: `%s`. Config: `%s` (SHA-256 `%s`, phase `%s`)." % (meta["run_folder_rel"], meta["config_rel"], meta["config_sha256"], meta["phase"]))
    L.append("")
    L.append("## 1. In short")
    L.append("")
    L.append("| Set | plays | selected | second code asked | status differs | beyond T_text | largest difference, text directions | "
             "one of library and own-direction cloud alone gives a radius | "
             "beyond T_own | largest difference, own directions | orbits that differ in a sign, K, a scope flag or a case | "
             "linearly unstable, not asked: orbits; with a multiplier of the second code; bin differs or not above 1 + 1e-4 or error | "
             "decided bars on the other side | words changed, own radii alone | words changed, own radii as evaluation 2 |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for name, so in sets_out.items():
        if not so.get("run"):
            L.append("| %s | %s | not run (%s) | | | | | | | | | | | | |" % (name, so["plays"], so.get("why_not_run")))
            continue
        c1, c2, st, d = so["c1"], so["c2_own_directions"], so["c2_linear_stability"], so.get("d")
        na = so["c2_orbits_not_asked"]
        L.append("| %s | %s | %d | %d | %d | %d | %s (%s) | %d | %d | %s (%s) | %d | %d; %d; %d | %s | %s | %s |" % (
            name, so["plays"], c1["counts"]["selected"], c1["counts"]["asked"], c1["counts"]["status_differs"],
            c1["counts"]["beyond_T_text"], fmt_g(c1["largest_relative_difference"], 3), c1["largest_orbit"],
            c2["counts"]["own_directions_give_no_radius_and_the_library_does"] + c2["counts"]["own_directions_give_a_radius_and_the_library_does_not"],
            c2["counts"]["beyond_T_own"], fmt_pct(c2["largest_relative_difference"]), c2["largest_orbit"],
            len(st["orbits_that_differ_in_a_sign_K_a_scope_flag_or_a_case"]),
            na["orbits_not_asked"], na["with_a_multiplier_of_the_second_code"], na["bin_differs"] + na["not_more_than_1e-4_above_1"] + na["errors"],
            "not formed" if d is None else len(d["decided_bars_that_the_own_direction_radii_put_on_the_other_side"]),
            "not formed" if d is None else len(d["words_that_change_with_the_own_direction_radii_alone"]),
            "not formed" if d is None else len(d["words_that_change_with_the_own_direction_radii_in_the_place_of_evaluation_2"])))
    L.append("")
    L.append("T_text = %g and T_own = %g are those of the config. A difference is abs(P of the second code / P of the library - 1), "
             "the larger of the two forms (protocol 7.2); \"beyond\" is strictly greater." % (meta["T_text"], meta["T_own"]))
    L.append("")
    if concl is not None:
        L.append("Patterns, mark, combination and named rule (protocol 9.5 to 9.7), formed by `recompute.conclude`:")
        L.append("")
        L.append("| | registered (pipeline's `r4_conclusion.json`) | registered, formed here | own-direction radii alone | own-direction radii in the place of evaluation 2 |")
        L.append("|---|---|---|---|---|")
        for key in concl["registered_formed_here"]:
            L.append("| %s | %s | %s | %s | %s |" % (
                key, fmt_g((concl.get("registered_pipeline") or {}).get(key)) if concl.get("registered_pipeline") else "file not read",
                fmt_g(concl["registered_formed_here"][key]), fmt_g(concl["own_alone"][key]), fmt_g(concl["own_as_2"][key])))
        L.append("")
    L.append("**Findings that set exit code 1: %d.** Notes that do not: %d. Both lists are in section 6." % (len(book.findings), len(book.notes)))
    L.append("")

    L.append("## 2. Files read, and their checksums")
    L.append("")
    L.append("| Check | stated | found | equal |")
    L.append("|---|---|---|---|")
    for ch in meta["checks"]:
        L.append("| %s | `%s` | `%s` | %s |" % (ch["check"], ch["stated"], ch["found"], "yes" if ch["equal"] else "**no**"))
    L.append("")

    L.append("## 3. Part (c1): the two sealed prediction files against each other")
    L.append("")
    L.append("`predictions.csv` (library, registered cloud, seed 1: `P_R`, `P_V`) against `second_code.csv` (second code, directions of "
             "the text: `P_R_s1`, `P_V_s1`). In the status pairs, `not_regular` is the prediction kind that the pipeline writes for a "
             "linearly unstable orbit, and \"not asked\" says that the second code was not asked for it (protocol 7.1); section 4.3 "
             "holds what was formed of the second code for these orbits.")
    L.append("")
    L.append("| Set | status pairs library / second code | both give a radius | one code alone | beyond T_text | largest, form R | largest, form V | "
             "more than 5 % beyond | record of stage seal: beyond, one code, largest | equal to this count |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    for name, so in sets_out.items():
        if not so.get("run"):
            continue
        c1 = so["c1"]
        pairs = "; ".join("%s: %d" % kv for kv in sorted(c1["status_pairs_library_second"].items()))
        sr = c1["against_the_record_of_stage_seal"]
        ss = sr.get("stage_seal") or {}
        L.append("| %s | %s | %d | %d | %d | %s (%s) | %s (%s) | %s | %s | %s |" % (
            name, pairs, c1["counts"]["both_codes_give_a_radius"], c1["counts"]["one_code_alone_gives_a_radius"],
            c1["counts"]["beyond_T_text"],
            fmt_g(c1["largest_per_form"]["R"]["rel_diff"], 3), c1["largest_per_form"]["R"]["orbit"],
            fmt_g(c1["largest_per_form"]["V"]["rel_diff"], 3), c1["largest_per_form"]["V"]["orbit"],
            "yes" if c1["deviation_more_than_5_percent_beyond_T_text"] else "no",
            ("%s, %s, %s" % (fmt_g(ss.get("second_beyond_T_text")), fmt_g(ss.get("second_only_one_code")), fmt_g(ss.get("largest_second_rel_diff"), 3)))
            if ss else "no record", {True: "yes", False: "**no**", None: "not compared"}[sr.get("equal")]))
    L.append("")
    for name, so in sets_out.items():
        if not so.get("run"):
            continue
        c1 = so["c1"]
        cols = c1["columns_of_predictions_csv_that_differ_from_this_count"]
        L.append("- **%s.** Ids and order of the selected linearly stable orbits, of `second_input.jsonl` and of `second_code.csv` agree: %s. "
                 "Columns of `predictions.csv` written at the seal that differ from this count (orbits): second_status %d, second_case %d, "
                 "the five number cells of the second-code block %d, second_rel_diff beyond 1e-9 %d (not the same double: %d), "
                 "second_beyond_T_text %d, second_only_one_code %d. Largest difference of a cloud quantity with the text's directions "
                 "(no tolerance is registered for these): rho_geo %s, rho_res %s, E_perp %s."
                 % (name, "yes" if c1["ids_and_order_of_the_three_files_agree"] else "**no**", cols["second_status"], cols["second_case"],
                    cols["number_cells_of_the_second_code_block"], cols["second_rel_diff_beyond_1e-9"], cols["second_rel_diff_not_the_same_double"],
                    cols["second_beyond_T_text"], cols["second_only_one_code"],
                    *[fmt_g((c1["largest_difference_of_cloud_quantities_text_directions_no_tolerance_registered"][q] or {}).get("rel_diff"), 3)
                      for q in ("rho_geo", "rho_res", "E_perp")]))
        for dd in c1["orbits_on_which_the_status_differs"]:
            L.append("  - status differs: `%s`: library %s (reason %r), second code %s (case %r, note %r)"
                     % (dd["orbit"], dd["library"], dd["library_abstain_reason"], dd["second_code"], dd["second_case"], dd["second_note"]))
        for b in c1["orbits_beyond_T_text"]:
            L.append("  - beyond T_text: `%s`: %s (form R %s, form V %s)" % (b["orbit"], fmt_g(b["rel_diff"]), fmt_g(b["rel_diff_R"]), fmt_g(b["rel_diff_V"])))
    L.append("")

    L.append("## 4. Part (c2): the second code with its own directions and its own linear stability quantities")
    L.append("")
    L.append("### 4.1 Own directions")
    L.append("")
    L.append("The radii are the columns `P_R_own` and `P_V_own` of the sealed `second_code.csv`: the command line of `r4second.py` forms the "
             "cloud of own directions on every call (numpy PCG64, seed 136004), so the file that was sealed before any neighbour run holds them. "
             + meta["rerun_text"])
    L.append("")
    L.append("| Set | orbits | both give a radius | one alone | beyond T_own (orbits; form R; form V) | largest, form R | largest, form V | "
             "median, form R; form V | largest own against text directions of the second code, form R; form V | flags or carrier lines that differ: text directions; own directions |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    for name, so in sets_out.items():
        if not so.get("run"):
            continue
        c2 = so["c2_own_directions"]
        n = c2["counts"]
        lv = c2["largest_own_against_text_directions_of_the_second_code"]
        fl = c2["flags_and_carrier_lines_that_differ_from_the_library"]
        L.append("| %s | %d | %d | %d | %d; %d; %d | %s (%s) | %s (%s) | %s; %s | %s; %s | %d; %d |" % (
            name, n["asked_with_a_row"], n["library_and_own_directions_both_give_a_radius"],
            n["own_directions_give_no_radius_and_the_library_does"] + n["own_directions_give_a_radius_and_the_library_does_not"],
            n["beyond_T_own"], n["beyond_T_own_form_R"], n["beyond_T_own_form_V"],
            fmt_pct(c2["largest_per_form"]["R"]["rel_diff"]), c2["largest_per_form"]["R"]["orbit"],
            fmt_pct(c2["largest_per_form"]["V"]["rel_diff"]), c2["largest_per_form"]["V"]["orbit"],
            fmt_pct(c2["median_per_form"]["R"]), fmt_pct(c2["median_per_form"]["V"]),
            fmt_pct((lv["R"] or {}).get("rel_diff")), fmt_pct((lv["V"] or {}).get("rel_diff")),
            len(fl["text_directions"]), len(fl["own_directions"])))
    L.append("")
    for name, so in sets_out.items():
        if not so.get("run"):
            continue
        c2 = so["c2_own_directions"]
        for b in c2["orbits_beyond_T_own"]:
            L.append("- %s, beyond T_own: `%s`: %s (form R %s, form V %s; ill-conditioned flags of the library R %s, V %s)"
                     % (name, b["orbit"], fmt_pct(b["rel_diff"]), fmt_pct(b["rel_diff_R"]), fmt_pct(b["rel_diff_V"]),
                        b["ill_conditioned_R"], b["ill_conditioned_V"]))
        for fd in c2["flags_and_carrier_lines_that_differ_from_the_library"]["own_directions"]:
            L.append("- %s, own directions, `%s`: `%s` is %s in the library and `%s` is %s in the second code"
                     % (name, fd["orbit"], fd["library_column"], fd["library"], fd["second_code_column"], fd["second_code"]))
    L.append("")
    L.append("### 4.2 Linear stability quantities")
    L.append("")
    L.append("What the second code computes itself, and what it does not: it integrates its own flow matrix over one period and takes, for each "
             "stored angle, the eigenvalue of its own return map nearest to it; from that it forms the eigenvalue miss (`eig_miss`), the two signs "
             "(`krein_map_1`, `krein_map_2`) and, by its check of section 2.1 of the rule text, K (`K_text_check`). These four are columns of the "
             "sealed file. The angles of the chosen eigenvalues are not a column; they are formed here by one further call of the functions of "
             "`r4second.py` (no cloud). The second code has no computation of m, of the label of labeller A, or of the twist status: m is compared "
             "as handed over only, and scope conditions 1 and 2 are not formed again.")
    L.append("")
    L.append("| Set | orbits | handed cells compared; differing | signs differ from stored | K of the second code differs | on a line differs | "
             "largest eigenvalue miss: second code; library | call made; errors; not reproducing the sealed columns | "
             "largest abs(own angle - stored angle), turns | largest abs(modulus - 1) of the two chosen eigenvalues | "
             "smallest distance of an own angle from 0 and 1/2 (limit 0.003) | smallest turns in the horizon (limit 20) | scope flags that differ |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for name, so in sets_out.items():
        if not so.get("run"):
            continue
        st = so["c2_linear_stability"]
        n, lg = st["counts"], st["largest"]

        def lv_(k, digits=3):
            return fmt_g((lg.get(k) or {}).get("value"), digits)
        L.append("| %s | %d | %d; %d | %d | %d | %d | %s; %s | %d; %d; %d | %s | %s | %s | %s | %d |" % (
            name, n["orbits"], n["handed_cells_compared"], n["handed_cells_that_differ_from_predictions_csv"],
            n["krein_sign_differs_from_the_stored_sign"], n["K_text_check_differs_from_K"], n["n_on_line_differs_from_on_a_line"],
            lv_("eig_miss_second"), lv_("eig_miss_library"), n["call_made"], n["call_error"], n["call_does_not_reproduce_the_sealed_columns"],
            lv_("omega_diff_turns"), lv_("abs_modulus_minus_1"), lv_("smallest_angle_distance_min_own", 5),
            lv_("smallest_turns_min_own", 5), n["scope_flag_differs_with_own_angles"]))
    L.append("")
    for name, so in sets_out.items():
        if not so.get("run"):
            continue
        st = so["c2_linear_stability"]
        lg = st["largest"]
        if st.get("further_call_made"):
            L.append("- %s: the smallest distance from the point of a stored angle on the unit circle to the eigenvalue that is next after "
                     "the chosen one is %s (the pairing of eigenvalue and stored angle is by the nearest); the largest abs(modulus - 1) over "
                     "all 12 eigenvalues of the second code's return map is %s (printed, read against no bar; the figure is over all 12 "
                     "eigenvalues, among them those that belong to the conserved quantities and lie at 1 in exact arithmetic, which this "
                     "script does not separate from the others); the largest difference of "
                     "`angle_distance_min` and of `turns_min` between the sealed columns and the own angles is %s and %s; `kappa_exact` and "
                     "`rho_S2` differ between the two codes by a relative %s and %s at most."
                     % (name, fmt_g((lg.get("smallest_next_nearest_eigenvalue_distance") or {}).get("value"), 3),
                        fmt_g((lg.get("largest_abs_modulus_minus_1_of_all_12") or {}).get("value"), 3),
                        fmt_g((lg.get("angle_distance_min_diff") or {}).get("value"), 3), fmt_g((lg.get("turns_min_diff") or {}).get("value"), 3),
                        fmt_g((lg.get("kappa_exact_rel_diff") or {}).get("value"), 3), fmt_g((lg.get("rho_S2_rel_diff") or {}).get("value"), 3)))
        else:
            L.append("- %s: the further call was not made; only the sealed columns were compared." % name)
        for dd in st["orbits_that_differ_in_a_sign_K_a_scope_flag_or_a_case"]:
            L.append("- %s, `%s`: %s" % (name, dd["orbit"], "; ".join(dd["what"])))
    L.append("")

    L.append("### 4.3 The selected orbits for which the second code was not asked (linearly unstable)")
    L.append("")
    L.append("Added in version 4 of the script, after the check of version 3 and before the script was run on the test run. Protocol 13.5 (c) "
             "says \"on every selected orbit\"; protocol 7.1 says that the second code is not asked for a linearly unstable orbit, and its "
             "sealed file holds nothing for one. What can be formed of the second code for such an orbit is its own return map: the flow "
             "matrix over one period by `r4second.integrate_flow` from the `orb` entry of `prep.jsonl`, turned back by `r4second.rotation12`, "
             "as `r4second.mode_vectors` forms it. The largest modulus of its eigenvalues is set beside the column `mu` of `predictions.csv` "
             "(the largest multiplier modulus by labeller A). **No tolerance is registered for this difference.** A finding is written when "
             "the call ends with an error, when the two values fall into different bins of the W sentence (protocol 9.4), or when the second "
             "code's largest modulus is not more than 1e-4 above 1. The verdict of labeller A itself (its margin and its ladder of "
             "precisions) is not formed again, and no predicted radius and no bar is formed from these orbits.")
    L.append("")
    L.append("| Set | selected orbits not asked | with a multiplier of the second code | errors | largest abs(second code / mu - 1) (orbit) | "
             "smallest multiplier of the second code (orbit) | largest multiplier of the second code | orbits by bin, mu | "
             "orbits by bin, second code | bin differs | not more than 1e-4 above 1 | period, rotation, masses of prep.jsonl against predictions.csv: cells compared; differing |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for name, so in sets_out.items():
        if not so.get("run"):
            continue
        u = so["c2_orbits_not_asked"]
        L.append("| %s | %d | %d | %d | %s (%s) | %s (%s) | %s | %s | %s | %d | %d | %d; %d |" % (
            name, u["orbits_not_asked"], u["with_a_multiplier_of_the_second_code"], u["errors"],
            fmt_g(u["largest_relative_difference"], 3), u["largest_orbit"],
            fmt_g(u["smallest_multiplier_of_the_second_code"], 8), u["smallest_orbit"], fmt_g(u["largest_multiplier_of_the_second_code"], 8),
            "; ".join("%s: %d" % kv for kv in sorted(u["orbits_by_bin_mu"].items())) or "none",
            "; ".join("%s: %d" % kv for kv in sorted(u["orbits_by_bin_second_code"].items())) or "none",
            u["bin_differs"], u["not_more_than_1e-4_above_1"], u["handed_cells_compared"], u["handed_cells_that_differ"]))
    L.append("")
    L.append("| Set | orbit | role | mu of predictions.csv | largest modulus, second code's return map | abs(second code / mu - 1) | bin, mu | bin, second code |")
    L.append("|---|---|---|---|---|---|---|---|")
    for name, so in sets_out.items():
        if not so.get("run"):
            continue
        for r in so["c2_orbits_not_asked"]["orbits"]:
            L.append("| %s | `%s` | %s | %s | %s | %s | %s | %s |" % (
                name, r["orbit"], r.get("role"), fmt_g(r.get("mu_of_predictions_csv"), 12),
                fmt_g(r.get("largest_modulus_second_code"), 12) if "error" not in r else "error: %s" % r["error"],
                fmt_g(r.get("rel_diff"), 3), r.get("bin_mu", "no value"), r.get("bin_second_code", "no value")))
    L.append("")
    L.append("## 5. Part (d): every bar again with the own-direction radii")
    L.append("")
    for r in readings:
        L.append("- " + r)
    L.append("")
    for name, so in sets_out.items():
        if not so.get("run"):
            continue
        d = so.get("d")
        if d is None:
            L.append("### %s: not formed (%s)" % (name, so.get("d_not_formed")))
            L.append("")
            continue
        L.append("### %s (plays %s)" % (name, so["plays"]))
        L.append("")
        L.append("Registered values are those of %s. The registered analysis formed here through `recompute.py`: %d entries compared with the "
                 "pipeline's file, %d differ. Orbits that kept the radii of `recompute.py` in the substitution because the second code has no row "
                 "for them and they have a radius: %d."
                 % ("the pipeline's `analysis/r4_analysis_%s.json`" % name if so["d_registered_source"] == "pipeline"
                    else "`recompute.py` (the pipeline's analysis file was not found)",
                    so["d_registered_compared"], len(so["d_registered_differences"]), so["d_orbits_kept"]))
        L.append("")
        L.append("| Bar | read for a verdict here | statistic | registered, evaluations 1 to 5 | registered outcomes | registered word | "
                 "own-direction radii: statistic | outcome | inside the range of the five | word, own radii alone | word, own radii as evaluation 2 |")
        L.append("|---|---|---|---|---|---|---|---|---|---|---|")
        for row in d["rows"]:
            ins = row.get("own_statistic_inside_the_range_of_the_five_registered") or {}
            L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                row["bar"], "yes" if row["read_for_a_verdict_on_this_set"] else "no", " / ".join(row["statistic"]),
                "; ".join(stat_text(s) for s in row["registered_evaluations"]) or "none",
                ", ".join(str(o) for o in row["registered_outcomes"]) or "none", row["registered_word"],
                stat_text(row["own_directions_statistic"]) if row["own_directions_statistic"] else "none",
                row["own_directions_outcome"], " / ".join(fmt_g(ins[k]) for k in ins) or "no value",
                row["word_with_the_own_direction_radii_alone"], row["word_with_the_own_direction_radii_in_the_place_of_evaluation_2"]))
        L.append("")
        for row in d["rows"]:
            reg5 = row.get("five_percent_rule_registered") or []
            own5 = row.get("five_percent_rule_own_directions")
            if any(reg5) or own5:
                L.append("- The 5 %% rule (protocol 8.7; it is read first and makes the evaluation count as not met), %s: holds in the registered "
                         "evaluations %s; with the own-direction radii: %s." % (
                             row["bar"], ", ".join(str(i + 1) for i, h in enumerate(reg5) if h) or "none", "holds" if own5 else "does not hold"))
        L.append("")
        w = so["d_words"]
        L.append("| Word | registered | own-direction radii alone | own-direction radii as evaluation 2 |")
        L.append("|---|---|---|---|")
        for key in w["registered"]:
            L.append("| %s | %s | %s | %s |" % (key, fmt_g(w["registered"][key]), fmt_g(w["own_alone"].get(key)), fmt_g(w["own_as_2"].get(key))))
        L.append("")
        L.append("Decided bars that the own-direction radii put on the other side: %d. Bars not decided in the registered analysis (listed with "
                 "the outcome of the own-direction radii, no side is defined for them): %d."
                 % (len(d["decided_bars_that_the_own_direction_radii_put_on_the_other_side"]),
                    len(d["bars_not_decided_in_the_registered_analysis_with_the_outcome_of_the_own_direction_radii"])))
        for u in d["bars_not_decided_in_the_registered_analysis_with_the_outcome_of_the_own_direction_radii"]:
            L.append("- not decided in the registered analysis: %s (registered word %r, outcomes %s); own-direction radii: %s, statistic %s"
                     % (u["bar"], u["registered_word"], ", ".join(str(o) for o in u["registered_outcomes"]), u["own_directions_outcome"],
                        stat_text(u["own_directions_statistic"])))
        L.append("")

    L.append("## 6. Findings and notes")
    L.append("")
    L.append("By protocol 13.5 a decided bar that the recomputation finds on the other side is a deviation. This script lists; whether an item "
             "is a deviation is the coordinator's decision.")
    L.append("")
    if book.findings:
        L.append("Findings (each sets exit code 1):")
        L.append("")
        for i, f in enumerate(book.findings, 1):
            L.append("%d. [%s] %s: %s" % (i, f["kind"], f["set"], f["text"]))
    else:
        L.append("Findings: none.")
    L.append("")
    if book.notes:
        L.append("Notes (they do not set the exit code):")
        L.append("")
        for i, f in enumerate(book.notes, 1):
            L.append("%d. %s: %s" % (i, f["set"], f["text"]))
    else:
        L.append("Notes: none.")
    L.append("")
    L.append("## 7. What this script did not check")
    L.append("")
    for t in meta["not_checked"]:
        L.append("- " + t)
    L.append("")
    with open(path, "w") as f:
        f.write("\n".join(L))


# --------------------------------------------------------------------------------------
# command line
# --------------------------------------------------------------------------------------

READINGS = [
    "**How the radii were put in.** `recompute.py` is loaded as a module and is not changed. Its function `eval_radii(row, form, T_own)`, "
    "which returns the five radii of protocol 7.1 for one orbit and one form, is replaced for the time of a call of `recompute.analyse_set`; "
    "every statistic, outcome and word is then formed by the functions of `recompute.py` (`analyse_set`, with `t1_of_form`, `t2_of_form`, "
    "`opponents_of`, `t3_of_form`, `word_and_class`, `five_percent`, and `conclude` for the patterns, the mark, the combination and the named rule).",
    "**One evaluation in place of five.** The protocol's bars read five evaluations; part (d) of 13.5 reads one further set of radii and the "
    "protocol does not say how \"met in all five\" is read for it. Reading taken: the own-direction radius of the second code stands in all "
    "five places. A bar is then met when that one evaluation meets it and not met when it does not; \"not decided\" cannot arise; T1 is "
    "\"uninformative\" (condition 3) when that one evaluation is split; a T3 word is the word of that one evaluation. The factors 1 - T_own "
    "and 1 + T_own of evaluations 3 and 4 are not applied to the own-direction radii.",
    "**The second reading given beside it.** The own-direction radius takes the place of evaluation 2 (the second code with the text's "
    "directions) and evaluations 1, 3, 4 and 5 stay as registered; the bars then read five evaluations by the rule of protocol 7.1.",
    "**An orbit on which the cloud of own directions gives no radius** has no radius in that evaluation: it abstains there, counts as wrong on "
    "each of its near pairs and is counted in the 5 % rule (the rule of protocol 7.1 for evaluation 2, taken over). A linearly unstable orbit, "
    "for which the second code is not asked, keeps what `recompute.py` gives it; no bar that reads a predicted radius reads such an orbit.",
    "**\"On the other side\".** A bar counts as decided when the registered analysis gives it the word met or not met (T3: ahead, level or "
    "behind), and only where the protocol reads it for a verdict on that set (T1, T2, T3 on a set that plays N1, N2 or N3, T2 only when it is "
    "read; C on U4; the control check on K). It is listed as on the other side when the outcome of the own-direction evaluation is not the "
    "outcome that all five registered evaluations have. Bars formed on a set where the protocol reads no verdict from them are printed and "
    "not counted.",
    "**Not formed again:** bar W (it reads no predicted radius; its word is printed and is the same by construction), the horizon part "
    "(H1 to H4), the readings with no verdict, and the sentences.",
]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Parts (c) and (d) of the independent recomputation of round 4 (protocol 13.5); "
                                             "made after the result was known")
    ap.add_argument("--run-folder", required=True)
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=1, help="processes for the call of the second code's functions (at most %d)" % MAX_WORKERS)
    ap.add_argument("--no-stability-call", action="store_true",
                    help="leave out the further call of r4second.py for the own angles; the sealed columns are still compared")
    ap.add_argument("--rerun-second-code", action="store_true",
                    help="also run r4second.py on the sealed second_input.jsonl of each set, into --out, and compare the bytes")
    args = ap.parse_args(argv)

    try:
        return run(args)
    except Refused as exc:
        sys.stderr.write("refused: %s\n" % exc)
        return EXIT_REFUSED
    except Exception:
        import traceback
        traceback.print_exc()
        sys.stdout.flush()
        sys.stderr.write("ERROR: parts_c_d.py ended with an error of its own; no result of this run is to be read (exit code %d)\n" % EXIT_ERROR)
        return EXIT_ERROR


def run(args):
    if os.environ.get("RFI_UNSEAL_LOCKBOX"):
        raise Refused("RFI_UNSEAL_LOCKBOX is set")
    run_folder = os.path.realpath(args.run_folder)
    outdir = os.path.realpath(args.out)
    if not os.path.isdir(run_folder):
        raise Refused("no such run folder: %s" % run_folder)
    if inside(outdir, run_folder):
        raise Refused("--out lies inside the run folder")
    if inside(outdir, os.path.join(CAMPAIGN, "results", "137_round4_test")) or \
            (os.sep + os.path.join("results", "137_round4_test") + os.sep) in (outdir + os.sep):
        raise Refused("--out lies under results/137_round4_test")
    if inside(outdir, os.path.join(CAMPAIGN, "experiments")):
        raise Refused("--out lies under experiments/")
    for mod in list(sys.modules.values()):
        f = getattr(mod, "__file__", None) or ""
        if "137_round4_test" in f:
            raise Refused("a module of experiments/137_round4_test is loaded: %s" % f)
    for pth in (args.config, RECOMPUTE_PATH, SECOND_PATH):
        if not os.path.exists(pth):
            raise Refused("file missing: %s" % pth)
    workers = max(1, min(int(args.workers), MAX_WORKERS))

    cfg = read_json(args.config)
    cfg["__path__"] = os.path.realpath(args.config)
    cfg_sha = sha256_file(args.config)
    phase = cfg.get("phase")
    mark = "rehearsal on development orbits" if phase == "development_rehearsal" else None
    t_text = float(cfg["tolerance"]["T_text"])
    t_own = float(cfg["tolerance"]["T_own"])
    order = cfg.get("order_of_sets") or list(cfg["sets"].keys())
    book = Book()
    checks = []

    def check(what, stated, found):
        eq = stated is not None and stated == found
        checks.append({"check": what, "stated": stated, "found": found, "equal": eq})
        if not eq:
            book.finding("checksum", "run", "%s: stated %s, found %s" % (what, stated, found))

    rc_sha, second_sha = sha256_file(RECOMPUTE_PATH), sha256_file(SECOND_PATH)
    second_version = load_module("r4second", SECOND_PATH).VERSION
    check("recompute.py against the checksum stated for the first pass", STATED_SHA["experiments/141_round4_recompute/recompute.py"], rc_sha)
    check("r4second.py against the checksum of the freeze manifest (protocol 7.3)", STATED_SHA[SECOND_REL.replace(os.sep, "/")], second_sha)
    anchor_path = os.path.join(run_folder, "seals_anchor.json")
    if os.path.exists(anchor_path):
        anchor = read_json(anchor_path)
        check("config_sha256 of seals_anchor.json against the config given", anchor.get("config_sha256"), cfg_sha)
    else:
        book.note("run", "the run folder holds no seals_anchor.json; the config was not checked against it")

    # ---- part (c), set by set
    sets_out, sets_inp, own_by_set, loaded = {}, {}, {}, {}
    t_start = time.time()
    for name in order:
        folder = os.path.join(run_folder, name)
        plays = cfg["sets"][name]["plays"]
        so = {"version": VERSION, "set": name, "plays": plays, "when": AFTER}
        if mark:
            so["what_this_is"] = mark
        sets_out[name] = so
        if not os.path.isdir(folder):
            so.update(run=False, why_not_run="no folder in the run folder")
            book.note(name, "no folder in the run folder")
            continue
        nr = os.path.join(folder, "not_run.json")
        if os.path.exists(nr):
            so.update(run=False, why_not_run=read_json(nr).get("why"))
            continue
        so["run"] = True
        pred, sec, inp = load_set_files(folder)
        seal = seal_lines(os.path.join(folder, "predictions.sha256"))
        sha = {f: sha256_file(os.path.join(folder, f)) for f in ("predictions.csv", "second_input.jsonl", "second_code.csv")}
        for f in sha:
            check("set %s: %s against its line of predictions.sha256" % (name, f), seal.get(f), sha[f])
        check("set %s: r4second.py against its line of predictions.sha256" % name, seal.get(SECOND_REL.replace(os.sep, "/")), second_sha)
        so["files_sha256"] = sha
        stamps = {"second_sha256": second_sha, "second_version": second_version,
                  "library_sha256": seal.get("experiments/132_round4_rule/r4_rule.py")}
        so["c1"], sec_by = part_c1(name, folder, pred, sec, inp, t_text, book, stamps)
        so["c2_own_directions"], own_by_set[name] = part_c2_own(name, pred, sec_by, t_own, book)
        sets_inp[name] = inp
        loaded[name] = (pred, sec_by, inp, folder, seal)

    # ---- the further call for the own angles
    calls = None
    call_seconds = None
    if not args.no_stability_call and sets_inp:
        t0 = time.time()
        calls = run_stability_calls(sets_inp, workers)
        call_seconds = time.time() - t0
    for name, (pred, sec_by, inp, folder, seal) in loaded.items():
        sets_out[name]["c2_linear_stability"] = part_c2_stability(name, pred, sec_by, inp, cfg, (calls or {}).get(name) if calls is not None else None, book)
        sets_out[name]["c2_linear_stability"]["further_call_made"] = calls is not None
        sets_out[name]["c2_orbits_not_asked"] = part_c2_not_asked(name, folder, pred, sec_by, cfg, book)
        if sets_out[name]["c2_orbits_not_asked"]["prep_jsonl_sha256"]:
            sets_out[name]["files_sha256"]["prep.jsonl (under no line of the seal by its own checksum)"] = \
                sets_out[name]["c2_orbits_not_asked"]["prep_jsonl_sha256"]

    # ---- the optional run of the second code
    rerun_text = "No new run of `r4second.py` was made for the radii."
    if args.rerun_second_code:
        os.makedirs(outdir, exist_ok=True)
        ok_all = True
        for name, (pred, sec_by, inp, folder, seal) in loaded.items():
            sets_out[name]["rerun_of_the_second_code"] = rerun_second(name, folder, outdir, workers, seal, book)
            ok_all = ok_all and bool(sets_out[name]["rerun_of_the_second_code"].get("same_bytes"))
        rerun_text = ("As a check, `r4second.py` was run again on the sealed `second_input.jsonl` of every set that was run, into the output "
                      "folder, with `--no-timing`: the new table has the bytes of the sealed `second_code.csv` for %s."
                      % ("every set" if ok_all else "NOT every set (see the findings)"))

    # ---- part (d)
    rc = load_module("recompute", RECOMPUTE_PATH)
    sub = Substitution(rc)
    rc.eval_radii = sub
    cost = None
    if os.path.exists(os.path.join(run_folder, "cost_after_main.json")):
        cost = read_json(os.path.join(run_folder, "cost_after_main.json"))
    passes = {}
    kept = {}
    for mode in ("registered", "own_alone", "own_as_2"):
        results, refused, warnings = {}, {}, []
        for name in order:
            folder = os.path.join(run_folder, name)
            if not os.path.isdir(folder):
                continue
            sub.mode, sub.own, sub.kept = mode, own_by_set.get(name, {}), 0
            try:
                res, _ = rc.analyse_set(name, cfg, folder, warnings, None)
            except rc.Refuse as exc:
                refused[name] = str(exc)
                continue
            results[name] = res
            kept[(mode, name)] = sub.kept
        concl = rc.conclude(cfg, results, {"not_formed_by_parts_c_d": True}, cost, warnings)
        passes[mode] = {"results": results, "refused": refused, "warnings": warnings, "conclusion": concl}
    rc.eval_radii = sub.original
    for name, why in passes["registered"]["refused"].items():
        book.finding("refused_set", name, "recompute.analyse_set refused the set: %s" % why)
    for w in passes["registered"]["warnings"]:
        book.note("run", "warning of recompute.py (registered pass): %s" % w)

    for name in order:
        so = sets_out[name]
        if not so.get("run"):
            continue
        if any(name not in passes[m]["results"] for m in passes):
            so["d"] = None
            so["d_not_formed"] = "recompute.analyse_set refused the set"
            continue
        plays = so["plays"]
        reg_here = view_recompute(passes["registered"]["results"][name], plays)
        own_a = view_recompute(passes["own_alone"]["results"][name], plays, first_only=True)
        own_b = view_recompute(passes["own_as_2"]["results"][name], plays)
        pa_path = os.path.join(run_folder, name, "analysis", "r4_analysis_%s.json" % name)
        reg_pipe = None
        if os.path.exists(pa_path):
            reg_pipe = view_pipeline(read_json(pa_path), plays)
            so["files_sha256"]["analysis/r4_analysis_%s.json" % name] = sha256_file(pa_path)
            ncmp, diffs = compare_views(reg_here, reg_pipe)
            so["d_registered_source"] = "pipeline"
        else:
            ncmp, diffs = 0, []
            so["d_registered_source"] = "recompute.py"
            book.finding("pipeline_file_missing", name, "analysis/r4_analysis_%s.json was not found; the registered values are those formed here" % name)
        so["d_registered_compared"] = ncmp
        so["d_registered_differences"] = diffs
        for dd in diffs:
            book.finding("registered_mismatch", name, "the registered analysis formed here through recompute.py differs from the pipeline's file: %s" % dd)
        so["d_orbits_kept"] = kept.get(("own_alone", name), 0)
        if so["d_orbits_kept"]:
            book.note(name, "%d radius cells of orbits without a row of the second code kept the registered radii in the substitution" % so["d_orbits_kept"])
        so["d"] = part_d_set(name, plays, reg_pipe, reg_here, own_a, own_b, book)
        reg_words = dict(reg_here["words"])
        if reg_pipe is not None:
            reg_words.update({k: v for k, v in reg_pipe["words"].items() if k in reg_words})
        so["d_words"] = {"registered": reg_words, "own_alone": own_a["words"], "own_as_2": own_b["words"]}
        so["d_views"] = {"registered_pipeline": reg_pipe, "registered_formed_here": reg_here, "own_alone": own_a,
                         "own_in_the_place_of_evaluation_2": own_b}
        so["d_abstentions_per_evaluation"] = {
            m: passes[m]["results"][name]["counts"]["abstentions_per_evaluation"] for m in passes}

    # ---- patterns, mark, combination
    concl = {"registered_formed_here": conclusion_words(passes["registered"]["conclusion"]),
             "own_alone": conclusion_words(passes["own_alone"]["conclusion"]),
             "own_as_2": conclusion_words(passes["own_as_2"]["conclusion"]), "registered_pipeline": None}
    pc_path = os.path.join(run_folder, "r4_conclusion.json")
    if os.path.exists(pc_path):
        concl["registered_pipeline"] = conclusion_words_pipeline(read_json(pc_path))
        for key, v in concl["registered_pipeline"].items():
            if v != concl["registered_formed_here"][key]:
                book.finding("registered_mismatch", "conclusion", "%s: pipeline %r, formed here through recompute.py %r"
                             % (key, v, concl["registered_formed_here"][key]))
    else:
        book.finding("pipeline_file_missing", "conclusion", "r4_conclusion.json was not found in the run folder")
    reg_c = concl["registered_pipeline"] or concl["registered_formed_here"]
    for key in concl["registered_formed_here"]:
        if concl["own_alone"][key] != reg_c[key]:
            book.finding("word_own_alone", "conclusion", "%s: registered %r, with the own-direction radii alone %r" % (key, reg_c[key], concl["own_alone"][key]))
        if concl["own_as_2"][key] != reg_c[key]:
            book.finding("word_own_as_evaluation_2", "conclusion", "%s: registered %r, with the own-direction radii in the place of evaluation 2 %r"
                         % (key, reg_c[key], concl["own_as_2"][key]))
    concl["sets"] = {m: passes[m]["conclusion"]["sets"] for m in passes}
    concl["patterns"] = {m: passes[m]["conclusion"]["patterns"] for m in passes}
    concl["mark"] = {m: passes[m]["conclusion"]["mark"] for m in passes}
    concl["combination"] = {m: passes[m]["conclusion"]["combination"] for m in passes}

    # ---- write
    os.makedirs(outdir, exist_ok=True)

    def relpath(p):
        p = os.path.realpath(p)
        return os.path.relpath(p, CAMPAIGN) if inside(p, CAMPAIGN) else p

    not_checked = [
        "The measured radii, the shares and the labels: parts (a) and (b) of protocol 13.5 are the two passes of experiment 141, not this script.",
        "Line 3 of the seal (the digest of the prediction inputs) and lines 2, 6, 7 and 9; lines 1, 4, 5 and 8 are checked in section 2.",
        "m: the second code has no computation of it. The label of labeller A and the twist status: the second code does not read them. "
        "For a selected linearly unstable orbit the largest modulus of the second code's own return map is set beside `mu` (section 4.3); "
        "the verdict of labeller A itself is not formed again, and no tolerance is registered for that difference.",
        "`prep.jsonl`, from which section 4.3 takes the starting state, has no line of its own in the seal (line 3 is a digest of the "
        "prediction inputs, which this script does not form again). Its period, rotation and masses are compared with `predictions.csv`; "
        "the starting state is read as it stands.",
        "Scope condition 3 with the own angles is formed with the K and m handed to the second code, not with the K and m of each of the "
        "three calculations of round 3 (protocol 4.1).",
        "The cloud of own directions is one cloud: one generator and one seed (numpy PCG64, seed 136004). The spread over seeds was not measured.",
        "Both codes use the same Taylor integrator package and read the same preparation rows (protocol 7.3); an error shared in these "
        "would not show here.",
        "Bar W, the horizon part (H1 to H4), the readings with no verdict and the sentences were not formed with the own-direction radii.",
        "The comparison of the registered analysis formed here with the pipeline's file covers the bars, outcomes and words of section 5 only; "
        "the full comparison is that of the first pass (`rc_compare.py`).",
    ]
    if calls is None:
        not_checked.append("The further call for the own angles was left out (--no-stability-call): only the sealed columns were compared.")
    meta = {"written": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), "run_folder_rel": relpath(run_folder), "config_rel": relpath(args.config),
            "config_sha256": cfg_sha, "phase": phase, "T_text": t_text, "T_own": t_own, "checks": checks, "rerun_text": rerun_text,
            "not_checked": not_checked}
    inputs = {"run_folder": run_folder, "config": os.path.realpath(args.config), "config_sha256": cfg_sha,
              "parts_c_d_sha256": sha256_file(os.path.realpath(__file__)), "recompute_sha256": rc_sha, "r4second_sha256": second_sha,
              "recompute_version": rc.VERSION, "workers": workers, "seconds_of_the_further_call": call_seconds,
              "seconds_in_all": time.time() - t_start, "python": sys.version.split()[0]}
    for name, so in sets_out.items():
        so["inputs"] = inputs
        so["findings"] = [f for f in book.findings if f["set"] == name]
        so["notes"] = [f for f in book.notes if f["set"] == name]
        with open(os.path.join(outdir, "parts_c_d_%s.json" % name), "w") as f:
            json.dump(jclean(so), f, indent=1, allow_nan=False)
            f.write("\n")
    top = {"version": VERSION, "when": AFTER, "inputs": inputs, "checksum_checks": checks, "tolerance": {"T_text": t_text, "T_own": t_own},
           "readings_of_part_d": READINGS, "conclusion": concl, "findings": book.findings, "notes": book.notes,
           "findings_by_kind": {}, "exit_code": EXIT_FINDINGS if book.findings else EXIT_OK,
           "sets_refused_by_recompute": {m: passes[m]["refused"] for m in passes}, "not_checked": not_checked}
    if mark:
        top["what_this_is"] = mark
    for f in book.findings:
        top["findings_by_kind"][f["kind"]] = top["findings_by_kind"].get(f["kind"], 0) + 1
    with open(os.path.join(outdir, "parts_c_d_conclusion.json"), "w") as f:
        json.dump(jclean(top), f, indent=1, allow_nan=False)
        f.write("\n")
    write_report(os.path.join(outdir, "PARTS_C_D_REPORT.md"), mark, meta, sets_out, concl, book, READINGS)
    written = ["parts_c_d_%s.json" % name for name in sets_out] + ["parts_c_d_conclusion.json", "PARTS_C_D_REPORT.md"]
    for name, so in sets_out.items():
        rr = so.get("rerun_of_the_second_code") or {}
        for key in ("output", "console"):
            if rr.get(key) and os.path.exists(rr[key]):
                written.append(os.path.basename(rr[key]))
    with open(os.path.join(outdir, "SHA256_outputs.txt"), "w") as f:
        for w in written:
            f.write("%s  %s\n" % (sha256_file(os.path.join(outdir, w)), w))

    # ---- console
    print("%s; %s" % (VERSION, AFTER))
    if mark:
        print(mark)
    for name, so in sets_out.items():
        if not so.get("run"):
            print("set %s: not run (%s)" % (name, so.get("why_not_run")))
            continue
        c1, c2, st, d = so["c1"], so["c2_own_directions"], so["c2_linear_stability"], so.get("d")
        na = so["c2_orbits_not_asked"]
        print("set %s: selected %d, second code asked %d; status differs %d; beyond T_text %d (largest %s); one of library and own-direction "
              "cloud alone gives a radius %d; beyond T_own %d (largest %s); "
              "orbits that differ in a sign, K, a scope flag or a case %d; linearly unstable orbits not asked %d, with a multiplier of the "
              "second code %d, largest abs(second code / mu - 1) %s, bin differs or not above 1 + 1e-4 or error %d; "
              "decided bars on the other side %s; words changed: own radii alone %s, "
              "own radii as evaluation 2 %s"
              % (name, c1["counts"]["selected"], c1["counts"]["asked"], c1["counts"]["status_differs"], c1["counts"]["beyond_T_text"],
                 fmt_g(c1["largest_relative_difference"], 3),
                 c2["counts"]["own_directions_give_no_radius_and_the_library_does"] + c2["counts"]["own_directions_give_a_radius_and_the_library_does_not"],
                 c2["counts"]["beyond_T_own"], fmt_pct(c2["largest_relative_difference"]),
                 len(st["orbits_that_differ_in_a_sign_K_a_scope_flag_or_a_case"]),
                 na["orbits_not_asked"], na["with_a_multiplier_of_the_second_code"], fmt_g(na["largest_relative_difference"], 3),
                 na["bin_differs"] + na["not_more_than_1e-4_above_1"] + na["errors"],
                 "not formed" if d is None else len(d["decided_bars_that_the_own_direction_radii_put_on_the_other_side"]),
                 "not formed" if d is None else len(d["words_that_change_with_the_own_direction_radii_alone"]),
                 "not formed" if d is None else len(d["words_that_change_with_the_own_direction_radii_in_the_place_of_evaluation_2"])))
    for m, label in (("registered", "registered, formed here"), ("own_alone", "own-direction radii alone"),
                     ("own_as_2", "own-direction radii as evaluation 2")):
        c = passes[m]["conclusion"]
        print("conclusion (%s): form R: pattern %s; form V: pattern %s; combination: %s; named rule: %s"
              % (label, c["patterns"]["R"]["letter"], c["patterns"]["V"]["letter"], c["combination"]["case"], c["named_rule"]))
    print("checksum checks: %d made, %d failed" % (len(checks), sum(1 for c in checks if not c["equal"])))
    for f in book.findings:
        print("FINDING [%s] %s: %s" % (f["kind"], f["set"], f["text"]))
    for f in book.notes:
        print("NOTE %s: %s" % (f["set"], f["text"]))
    print("findings: %d; notes: %d; written to %s" % (len(book.findings), len(book.notes), os.path.join(outdir, "PARTS_C_D_REPORT.md")))
    return EXIT_FINDINGS if book.findings else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
