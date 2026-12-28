#!/usr/bin/env python
"""raw_pass.py: the raw-record pass of the independent recomputation of round 4.

PROTOCOL_ROUND4.md section 13.5: (a) the chain of checksums; (b) the tables of the stages formed
again from the raw neighbour records. Written from the text of the protocol (sections 4, 10, 13)
and of experiments/137_round4_test/INTERFACE.md by an agent that wrote neither the pipeline nor
the first pass of the recomputation (recompute.py), and that had read neither when the first
version of this file was fixed by checksum.

What it does, per set of a run folder:
  1. the outcome label v2 of every neighbour record, at every horizon that the record holds, by
     the frozen function experiments/100_label_repair/label_v2.py (imported, not copied);
  2. per orbit and rung the neighbours planned, with a record, and regular over the horizon,
     against share_curves.csv, share_curves_long.csv, orbit_table.csv, horizon_table.csv,
     horizon_plan.json, the ladder of the config and the stage logs;
  3. the measured radius rho_50 and its code by the rule of protocol 4.4, written again here,
     against orbit_table.csv and, per horizon, horizon_table.csv;
  4. the re-check at tolerance 1e-15: neighbours re-checked and labels that change between
     regular and not regular, against orbit_table.csv, tables_meta.json and stages.jsonl;
  5. the long runs: their label at the main horizon against the main run of the same neighbour,
     and every row of horizon_neighbours.csv;
  6. chain.jsonl, the seal files, seals_anchor.json, and with --manifest and --logbook the
     manifest and the logbook;
  7. no prediction enters: see NO_PREDICTION below.

It writes raw_pass_<set>.json, raw_pass_run.json and RAW_PASS_REPORT.md into --out and nothing
else anywhere. It refuses to write inside the run folder or anywhere under
results/137_round4_test/. Exit code 0 only if no cell differs, no checksum check fails and no
record or file is out of place.

Command:
  .env/bin/python -B experiments/141_round4_recompute/raw_pass.py --run-folder <folder>
      --config <config> --out <folder> [--manifest ROUND4_FREEZE_MANIFEST.txt] [--logbook LOGBOOK.md]
      [--sets A,B] [--main-only]

It imports nothing of experiments/137_round4_test and nothing of recompute.py. One process; the
record files are read line by line.

Version 1 (SHA-256 4a48acdf2bf5e106e7710d681883a8b77965e25305336c04ca31263e4ea94358, kept as
results/141_round4_recompute/raw_pass/frozen_v1/raw_pass_v1.py) was fixed on 28 December 2026 at
06:31:28 GMT, before its author opened r4_tables.py. Changes of version 2, made after r4_tables.py
was read; none changes a count on the development rehearsal record (CHANGES_AFTER_V1 below):
  1. the column label_words_2000_differ is compared with the count that the column holds;
  2. the status cell of a planned long run without a result is "missing";
  3. energy_err_final follows the sentence of INTERFACE.md 5.6 to the letter (a fault of version 1);
  4. the records with a field linear_error are counted and compared with the stage log;
  5. the re-check cells of an orbit that is not complete are expected empty.
"""
from __future__ import annotations

import sys

sys.dont_write_bytecode = True

import argparse
import csv
import hashlib
import importlib.util
import json
import math
import os
import time
from pathlib import Path

VERSION = "raw_pass 2"
ROOT = Path(__file__).resolve().parents[2]
LABEL_FILE = "experiments/100_label_repair/label_v2.py"
PROTOCOL_FILE = "PROTOCOL_ROUND4.md"
BLIND_ROOT = "results/137_round4_test"

#: stage -> (record file, tag of the neighbour id); INTERFACE.md sections 3 and 5.4
JOB_FILES = {
    "neighbours": ("neighbours.jsonl", "iso"),
    "recheck": ("recheck_tol.jsonl", "tol"),
    "long": ("neighbours_long.jsonl", "long"),
    "recheck_long": ("recheck_long.jsonl", "longtol"),
}
#: integrator tolerance of the main runs and of the long runs (protocol 4.3)
MAIN_TOL = 1e-18
#: a record state that is no label: the record is an error line, the label needs a linear
#: excursion that the record does not hold, the stored span is not that of the rule, or a field
#: that the label reads is absent
NO_LABEL = ("ERROR", "NOLINEAR", "BADSPAN", "MALFORMED")
REGULAR = "regular_near"

#: the only columns of predictions.csv and of orbit_table.csv that are parsed. Every other cell of
#: those files is dropped by the reader before it is turned into a value.
PREDICTIONS_COLUMNS = ("set", "orbit_id", "selection_index", "role", "deciding", "mu")
ORBIT_TABLE_COLUMNS = ("set", "orbit_id", "selection_index", "n_neighbours_expected",
                       "n_neighbours_found", "n_linear_errors", "complete", "rho50_v2_final",
                       "rho50_code_v2_final", "rho50_v2_half", "rho50_code_v2_half", "tail",
                       "recrossing", "n_recheck", "n_recheck_label_changed")
ORBIT_TABLE_PREFIXES = ("share_v2_final_r", "share_v2_half_r", "n_regular_v2_final_r", "n_r")
HORIZON_TABLE_COLUMNS = ("set", "orbit_id", "rank", "planned", "n_long_expected", "n_long_found",
                         "complete_long", "labels_2000_compared", "labels_2000_differ",
                         "lowest_planned_rho", "top_planned_rho", "n_rungs", "rho50_main",
                         "code_main", "label_words_2000_differ", "scored")
HORIZON_TABLE_PREFIXES = ("rho50_",)
#: names that no reader of this file may ask for (predicted radii and what is formed from them)
PREDICTED = ("P_R", "P_V", "rho_geo", "rho_res", "E_perp", "cap", "rho_S2", "P_R_cloud2",
             "P_V_cloud2", "rho_geo_cloud2", "rho_res_cloud2", "E_perp_cloud2", "P_R_second",
             "P_V_second", "rho_geo_second", "rho_res_second", "E_perp_second", "second_rel_diff",
             "change_or_bound_dex")

NO_PREDICTION = (
    "No prediction enters this pass. It parses no predicted radius and compares nothing with "
    "one. predictions.csv, second_code.csv, second_input.jsonl and selection.json are hashed "
    "for the seal. Of predictions.csv only the columns set, orbit_id, selection_index, role, "
    "deciding and mu are parsed (mu, the largest multiplier modulus of the orbit, is an input "
    "of label v2). Of orbit_table.csv and horizon_table.csv only the columns of the neighbour "
    "counts, shares, measured radii and flags are parsed; the columns P_R and P_V and every "
    "other column copied from predictions.csv are dropped unread. For line 3 of the seal the "
    "rows of prep.jsonl and predict.jsonl are loaded as JSON, so the values of those rows pass "
    "through the process; of predict.jsonl only the keys id, K, m_1, m_2 and mu are used. No "
    "analysis file is opened.")

CHOICES = [
    ("C1", "mu, for the span P* of the linear excursion",
     "Protocol 4.2 defines P* from mu. The texts do not say from which file the tables take mu, "
     "nor whether they hand it to the label function. Taken: mu of predictions.csv (line 1 of "
     "the seal), handed to label_v2.label as context {'mu': mu}, so that the frozen function "
     "also compares the stored span with the span of the rule."),
    ("C2", "a record with a result",
     "Taken: a record line whose status is not 'error' (protocol 4.2: an escape, a close "
     "approach, the step limit or an energy error above the limit has a result). An error line "
     "is no record. A planned neighbour with no line, or with an error line only, is missing."),
    ("C3", "the linear excursion that the label needs",
     "Taken: the label needs the entry linear[N] of the record when the first three conditions "
     "of protocol 4.2 hold at N (label_v2.base_label gives 'regular'). A record with a result "
     "that lacks that entry, or whose stored span is not the span of the rule for mu, has no "
     "label at N and is counted as a linear error. The linear excursion is taken from the "
     "record itself only, also for a re-check record."),
    ("C4", "complete, and the horizons it is read on",
     "Protocol 4.3 does not say at which horizons a record must have its label. Taken: an orbit "
     "is complete when every planned neighbour (every rung of the ladder, k = 0 .. n - 1) has a "
     "record with a result whose label can be formed at every horizon that the tables of its "
     "stage read (main runs: 1,000 and 2,000 periods; long runs: every horizon of the set). The "
     "reading 'at 2,000 periods only' is formed beside it and the orbits on which the two "
     "readings differ are counted."),
    ("C5", "the label word 'fail' on a record with a result",
     "label_v2 gives 'fail' when a record with a result has no entry for the horizon or ended "
     "before it with a status other than escape, close or steplimit. The texts name no such "
     "case. Taken: the neighbour has a result, counts in n and in n_fail, and is not regular. "
     "The number of such labels is printed per set."),
    ("C6", "the columns n_regular_off and share_off of the share tables",
     "INTERFACE.md 5.5 names them and does not define them. Taken: the neighbours for which the "
     "first three conditions of protocol 4.2 hold (label_v2.base_label 'regular'), that is "
     "n_regular_near + n_regular_not_near."),
    ("C7", "the column n of the share tables, and rows of an orbit that is not complete",
     "Taken: n is the number of neighbours of the rung with a result. For a complete orbit a "
     "missing row is a difference. For an orbit that is not complete the rows that exist are "
     "compared and a missing row is noted and not counted as a difference; the cells of "
     "orbit_table.csv for its shares, radii and flags are expected empty (INTERFACE.md 5.5)."),
    ("C8", "n_neighbours_found, n_linear_errors",
     "Taken: n_neighbours_found is the number of planned neighbours with a result; "
     "n_linear_errors is the number of those whose label cannot be formed at 1,000 or at 2,000 "
     "periods (C3)."),
    ("C9", "the re-check counts",
     "Protocol 4.3 does not name the horizon. Taken: 2,000 periods (for the long runs the final "
     "horizon). n_recheck of an orbit is the number of planned re-checks (k a multiple of "
     "k_step) for which both the main record and the re-check record have a label at that "
     "horizon; a label changes when one is regular and the other is not. The cells of the "
     "table are expected empty for an orbit that is not complete, and the totals of the stage "
     "are compared with the sums over the complete orbits (read in r4_tables.py after version 1 "
     "was fixed); the sums over every orbit are printed beside them."),
    ("C10", "tolerance of rho_50",
     "rho_50 is formed by the rule of protocol 4.4 written again in this file (math.log, "
     "math.exp), not by the frozen rfi.neighbourhood.regular_radius. Taken as equal: equal codes "
     "and a relative difference of at most 1e-9, the tolerance that protocol 4.4 gives for the "
     "same comparison in the analysis; the largest relative difference and the number of values "
     "that are not equal to the last digit are printed."),
    ("C11", "tail and re-crossing",
     "Protocol 4.4: tail = 1 when the share at the top rung is above 0.1; re-crossing: code 0, a "
     "share of at least 1/2 at a rung above the upper rung of the crossing pair; code -1, a "
     "share of at least 1/2 at any rung; code +1, 0. Read at 2,000 periods."),
    ("C12", "the horizon list in force and the rung plan",
     "Taken: the orbits of horizon_list of selection.json, the first horizon_first_n of "
     "cost_after_main.json (key: the set that is played), or of the config when the cost file "
     "has no entry. The plan is formed again by protocol 10.1 from the rho_50 of this pass: "
     "rungs with -0.75 <= math.log10(rung / rho_50) <= 0.5; if more than six, the six with the "
     "smallest abs(log10), the lower rung on a tie; then both rungs of the crossing pair are "
     "added. No plan when the main runs are not complete (C4) or the code is not 0."),
    ("C13", "the horizon tables",
     "Taken: n_long_expected = planned rungs x n; n_long_found = planned long runs with a "
     "result; complete_long = 1 when every planned long run has a result and a label at every "
     "horizon of the set; scored = planned and complete_long (protocol 10.1); rho50_N by "
     "protocol 4.4 with the planned rungs as the ladder, empty when complete_long is not 1. "
     "labels_2000_compared = planned long runs for which the long run and the main run both "
     "have a label at 2,000 periods; labels_2000_differ = those where one is regular and the "
     "other is not. The count of protocol 10.2 (d), those where both are not regular and the "
     "two label words differ, is formed and printed. The column label_words_2000_differ, which "
     "INTERFACE.md does not list, holds every neighbour whose two words differ (read in "
     "r4_tables.py after version 1 was fixed) and is compared with the sum of the two counts. For an "
     "orbit of the list without a plan every count is 0, and an empty cell is taken as 0."),
    ("C14", "the rows of horizon_neighbours.csv",
     "Taken: one row per planned long run; regular_N is 1 or 0 where the long record has a label "
     "at N and empty otherwise; regular_main_2000 likewise from the main record; "
     "energy_err_final is horizons[final].energy_err when the run is alive at the final horizon "
     "and holds it, otherwise the record's own energy_err (INTERFACE.md 5.6); energy_miss_final "
     "= 1 when that value is above 1e-9; for a planned long run without a result the status is "
     "'missing' and every later cell of the row is empty (read in r4_tables.py after version 1 "
     "was fixed); rechecked = 1 when k is a multiple of k_step and a "
     "re-check record with a result exists; regular_final_recheck from the label of that "
     "record at the final horizon, empty when not re-checked or without a label."),
    ("C15", "several lines of chain.jsonl for one record file; several stage-log lines",
     "A job stage appends a line each time it ends. Taken: the last line for a record file must "
     "equal the file as it is (SHA-256 and number of lines); an earlier line with another "
     "checksum is printed as superseded and is not a failure. Of stages.jsonl the last line of "
     "each stage is compared."),
    ("C16", "several record lines for one neighbour",
     "Not foreseen by the texts. Taken: the last line with a result is used, and every repeated "
     "id is listed as out of place (exit code 1)."),
    ("C17", "the ladder of a set whose config names the pilot ladder file",
     "This pass does not open results/133_round4_pilot/pilot/ladder_result.json. For such a set "
     "the ladder of selection.json (line 2 of the seal) and of line 6 of the seal is compared "
     "with the row of the set in the table of protocol section 4.5, which prints three "
     "significant digits: taken as equal when every rung agrees to a relative 1e-12, with a "
     "note when a rung is not the same double. In a test run the ladder of a set whose ladder "
     "stands in the config is compared with both."),
    ("C18", "the median level shift of the share tables",
     "Not a whole number and no bar reads it. Compared as an extra: the median of the field "
     "level_shift over the records of the rung (mean of the two middle values), equal when the "
     "relative difference is at most 1e-12."),
    ("C19", "line 3 of the seal",
     "Formed again by the recipe of INTERFACE.md section 4: prep.jsonl gives orb (without "
     "cpu_per_period) and the twist entries status, omega, sigma, tau, action_unit that are "
     "present; predict.jsonl gives K, m = [m_1, m_2] (null when either is null) and mu; the "
     "last row of an id is used when a file holds several."),
]

CHANGES_AFTER_V1 = [
    ("1", "label_words_2000_differ of horizon_table.csv",
     "INTERFACE.md does not list this column. Version 1 took it as the count of protocol 10.2 (d): "
     "neighbours whose two labels at 2,000 periods are both not regular and differ in the word. "
     "r4_tables.py writes into it every neighbour whose two label words differ, those that differ "
     "between regular and not regular included. Version 2 compares the column with "
     "labels_2000_differ + (the count of version 1) and prints the count of version 1 beside it. "
     "No condition reads the column. On the rehearsal both counts are 0 in every row."),
    ("2", "status of a planned long run without a result, in horizon_neighbours.csv",
     "The texts name no value. Version 1 expected an empty cell (and 'error' for an error line); "
     "r4_tables.py writes 'missing' in both cases and leaves every later cell of the row empty, "
     "the cell 'rechecked' included, where version 1 expected 0. Version 2 expects 'missing' and "
     "empty cells. No such row exists on the rehearsal."),
    ("3", "energy_err_final",
     "A fault of version 1 against INTERFACE.md 5.6 ('the record's own energy_err when the run "
     "ended before it'): version 1 took horizons[final].energy_err whenever that key was present. "
     "Version 2 takes it only when the run is alive at the final horizon, and the record's own "
     "energy_err otherwise; an empty cell when neither is held. On the rehearsal no entry of a "
     "run that ended before a horizon holds an energy error, and the two versions give the same "
     "cells."),
    ("4", "records with a field linear_error",
     "Read in r4_tables.py and r4_workers.py after the freeze: the worker writes the field "
     "linear_error when the linear excursion could not be computed, and the tables read "
     "'complete' and n_linear_errors from that field, not from an attempt to form the label. "
     "This pass keeps choice C3 (the label is formed; protocol 4.3) and, new in version 2, counts "
     "the records that hold the field and compares the number with linear_errors of the stage "
     "log. The two readings give the same orbits unless a record that needs a linear excursion "
     "lacks it without the field, or holds the field without needing one."),
    ("5", "the re-check cells of an orbit that is not complete",
     "The texts do not say whether the re-checked neighbours of an orbit that is not complete "
     "are counted. Version 1 counted them. r4_tables.py leaves n_recheck and "
     "n_recheck_label_changed empty for such an orbit and sums the complete orbits. Version 2 "
     "expects empty cells there, compares the totals of the stage with the sums over the complete "
     "orbits, and prints the sums over every orbit beside them. Every orbit of the rehearsal is "
     "complete."),
]

#: places where r4_tables.py (read after version 1 was fixed) and this pass can give different
#: numbers. None arises unless a record with a result has no label (C3); the report prints the
#: number of such records per file.
KNOWN_IN_ADVANCE = [
    "complete, n_linear_errors, complete_long: the pipeline reads the field linear_error of the "
    "record; this pass forms the label (C3, C4).",
    "n_recheck, n_recheck_label_changed, regular_final_recheck: where a re-check record lacks the "
    "linear excursion at the horizon, the pipeline takes that of the main (or long) record of the "
    "same neighbour; this pass takes the record's own only (C3). The pipeline counts every "
    "re-check record that has a main record, and counts a label that cannot be formed against a "
    "label that can as a change; this pass counts pairs in which both labels can be formed (C9).",
    "labels_2000_compared, labels_2000_differ: the pipeline counts every planned long run for "
    "which both records exist, and a label that cannot be formed against one that can as a "
    "difference; protocol 10.2 leaves a neighbour without a label out of these sums, and so does "
    "this pass (C13).",
    "n_neighbours_found, n_long_found: the pipeline counts every record with a result of the "
    "orbit (for the long runs: on a planned rung); this pass counts planned neighbours with a "
    "result (C8) and lists a record of a neighbour that is not planned as out of place.",
]

NOT_CHECKED = [
    "The neighbour runs themselves: no neighbour is integrated again, no linear excursion is "
    "computed again, and no draw of the sampler is repeated. The pass starts from the record "
    "lines as they stand.",
    "Whether a record belongs to the orbit of the sealed files beyond its id, rung, rung value, "
    "draw index and tolerance (the starting state of a neighbour is not formed again).",
    "The columns turns_band, P_R, P_V, left_planned_rungs and change_or_bound_dex of "
    "horizon_table.csv, and every column of orbit_table.csv that is copied from "
    "predictions.csv: not parsed. The first pass of the recomputation (recompute.py) starts "
    "from these tables.",
    "The flags 'large displacement', 'ill-conditioned' and 'second code beyond T_text' "
    "(protocol 4.4): they are formed in stage 1 from predictions.",
    "timing.csv, cost_after_main.json beyond its key horizon_first_n, the selection walk, the "
    "scope, and every analysis file.",
    "The manifest as a whole (shasum -a 256 -c): with --manifest only the lines of the config, "
    "of label_v2.py and of the three rule files of the seal are compared.",
]


# ------------------------------------------------------------------------------------------------
# small helpers
# ------------------------------------------------------------------------------------------------

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def now():
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()) + " GMT"


def inside(child, parent):
    child, parent = Path(child).resolve(), Path(parent).resolve()
    return child == parent or parent in child.parents


def rel(path):
    try:
        return str(Path(path).resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def cell_int(text):
    """A whole number of a CSV cell; None for an empty cell; the text itself if it is neither."""
    if text is None:
        return None
    text = text.strip()
    if text == "":
        return None
    try:
        return int(text)
    except ValueError:
        try:
            v = float(text)
        except ValueError:
            return text
        return int(v) if v == int(v) else text


def cell_float(text):
    if text is None:
        return None
    text = text.strip()
    if text == "":
        return None
    try:
        return float(text)
    except ValueError:
        return text


def rel_diff(a, b):
    if a == b:
        return 0.0
    if not all(isinstance(v, float) and math.isfinite(v) for v in (a, b)):
        return math.inf
    return abs(a - b) / max(abs(a), abs(b))


def read_columns(path, names=(), prefixes=()):
    """Rows of a CSV file as dicts that hold only the named columns and those whose name begins
    with one of the prefixes. Every other cell is dropped before it is turned into a value."""
    for n in tuple(names) + tuple(prefixes):
        if n in PREDICTED:
            raise RuntimeError(f"refused: a reader of this pass asked for the column {n}")
    rows = []
    with open(path, newline="") as fh:
        rd = csv.reader(fh)
        header = next(rd)
        keep = [(i, h) for i, h in enumerate(header)
                if h not in PREDICTED and (h in names or any(h.startswith(p) for p in prefixes))]
        for line in rd:
            if not line:
                continue
            rows.append({h: (line[i] if i < len(line) else "") for i, h in keep})
    return [h for _, h in keep], rows


def read_json(path):
    with open(path) as fh:
        return json.load(fh)


def read_jsonl_small(path):
    out = []
    with open(path) as fh:
        for line in fh:
            if line.strip():
                out.append(json.loads(line))
    return out


def median(values):
    v = sorted(values)
    if not v:
        return None
    n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2.0


def rho50_rule(rungs, shares, level=0.5, factor=3.0):
    """Protocol 4.4. rungs going up, shares at them. Returns (rho_50, code, crossing pair or None)."""
    if shares[0] < level:
        return rungs[0] / factor, -1, None
    for i in range(len(rungs) - 1):
        if shares[i] >= level and shares[i + 1] < level:
            t = (shares[i] - level) / (shares[i] - shares[i + 1])
            la, lb = math.log(rungs[i]), math.log(rungs[i + 1])
            return math.exp(la + t * (lb - la)), 0, (i, i + 1)
    return rungs[-1] * factor, 1, None


def flags_rule(shares, code, pair, tail_above, level=0.5):
    """tail and re-crossing of protocol 4.4."""
    tail = int(shares[-1] > tail_above)
    if code == 0:
        rec = int(any(s >= level for s in shares[pair[1] + 1:]))
    elif code == -1:
        rec = int(any(s >= level for s in shares))
    else:
        rec = 0
    return tail, rec


def plan_rule(ladder, rho50, pair, below, above, nearest):
    """Protocol 10.1: the planned rung numbers of an orbit with rho_50 inside the ladder."""
    d = [(abs(math.log10(r / rho50)), j) for j, r in enumerate(ladder)
         if -below <= math.log10(r / rho50) <= above]
    if len(d) > nearest:
        d = sorted(d)[:nearest]
    return sorted(set(j for _, j in d) | set(pair))


def protocol_ladders(path):
    """The rows of the table of protocol section 4.5: {set: [rungs]}."""
    out, on = {}, False
    with open(path) as fh:
        for line in fh:
            if line.startswith("### 4.5"):
                on = True
                continue
            if on and line.startswith("#"):
                break
            if on and line.startswith("|"):
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                if len(cells) >= 3 and cells[1].isdigit():
                    rungs = [float(x) for x in cells[2].split(",")]
                    if len(rungs) == int(cells[1]):
                        out[cells[0]] = rungs
    return out


class Book:
    """Counts of cells compared and differing per part and sub-part; differences; things out of
    place; notes."""

    def __init__(self):
        self.parts = {}
        self.differences = []
        self.out_of_place = []
        self.notes = []

    def _slot(self, part, sub):
        return self.parts.setdefault(part, {}).setdefault(sub, {"compared": 0, "differing": 0})

    def cmp(self, part, sub, what, mine, theirs, where=None, equal=None):
        slot = self._slot(part, sub)
        slot["compared"] += 1
        ok = (mine == theirs) if equal is None else bool(equal)
        if not ok:
            slot["differing"] += 1
            self.differences.append({"part": part, "sub": sub, "what": what, "where": where or {},
                                     "this_pass": mine, "pipeline": theirs})
        return ok

    def odd(self, part, what, where=None):
        self.out_of_place.append({"part": part, "what": what, "where": where or {}})

    def note(self, part, text):
        self.notes.append({"part": part, "text": text})

    def totals(self):
        odd = {}
        for o in self.out_of_place:
            odd[o["part"]] = odd.get(o["part"], 0) + 1
        out = {}
        for part in sorted(set(self.parts) | set(odd)):
            subs = self.parts.get(part, {})
            out[part] = {"compared": sum(s["compared"] for s in subs.values()),
                         "differing": sum(s["differing"] for s in subs.values()),
                         "out_of_place": odd.get(part, 0)}
        return out

    def clean(self):
        return not self.differences and not self.out_of_place


# ------------------------------------------------------------------------------------------------
# the label
# ------------------------------------------------------------------------------------------------

def load_label(book, cfg, manifest):
    path = ROOT / LABEL_FILE
    sha = sha256_file(path)
    want = (cfg.get("label") or {}).get("sha256")
    book.cmp("6", "label file", "SHA-256 of label_v2.py against the config", sha, want)
    if manifest is not None:
        book.cmp("6", "label file", "SHA-256 of label_v2.py against the manifest", sha,
                 manifest.get(LABEL_FILE))
    spec = importlib.util.spec_from_file_location("label_v2_frozen", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    lab = cfg.get("label") or {}
    for key, name in (("c_linear", "C_LINEAR"), ("g_growth", "G_GROWTH"), ("megno_max", "MEGNO_MAX"),
                      ("energy_max", "ENERGY_MAX")):
        book.cmp("6", "label file", f"constant {name} of label_v2.py against the config",
                 getattr(mod, name), lab.get(key))
    return mod, sha


def label_at(LV2, rec, horizon, ctx):
    """Label v2 of a record at a horizon, or one of NO_LABEL, with a message."""
    if rec.get("status") == "error":
        return "ERROR", None
    try:
        base = LV2.base_label(rec, horizon)
    except Exception as exc:  # a field that the label reads is absent or of another kind
        return "MALFORMED", f"{type(exc).__name__}: {exc}"
    if base != "regular":
        return base, None
    lin = rec.get("linear")
    if not lin or str(int(horizon)) not in lin:
        return "NOLINEAR", None
    try:
        return LV2.label(rec, horizon, ctx), None
    except ValueError as exc:
        return "BADSPAN", str(exc)
    except Exception as exc:
        return "MALFORMED", f"{type(exc).__name__}: {exc}"


def stream_records(LV2, path, tag, horizons, mu_of, ladder, n_per, tol, book, part, k_step=None,
                   planned=None, test_phase=False):
    """Reads a record file line by line. Returns ({(orbit, j, k): (status, labels, level_shift,
    energy at the last horizon)}, counts). labels: one entry per horizon of `horizons`."""
    store, counts = {}, {"lines": 0, "empty_lines": 0, "records_with_a_result": 0, "error_lines": 0,
                         "reused_records": 0, "status": {}, "labels": {str(h): {} for h in horizons},
                         "repeated_ids": 0, "out_of_plan": 0, "field_faults": 0,
                         "records_with_the_field_linear_error": 0}
    final = horizons[-1]
    want_keys = {str(h) for h in horizons}
    with open(path, "rb") as fh:
        for ln, raw in enumerate(fh, 1):
            if not raw.strip():
                counts["empty_lines"] += 1
                continue
            counts["lines"] += 1
            try:
                rec = json.loads(raw)
            except ValueError:
                book.odd(part, "a line that is not JSON", {"file": path.name, "line": ln})
                counts["field_faults"] += 1
                continue
            orbit, j, k, rid = rec.get("orbit"), rec.get("rho_index"), rec.get("k"), rec.get("id")
            where = {"file": path.name, "line": ln, "id": rid}
            status = rec.get("status")
            counts["status"][status] = counts["status"].get(status, 0) + 1
            if rec.get("linear_error"):
                counts["records_with_the_field_linear_error"] += 1
            if "reused_from" in rec:
                counts["reused_records"] += 1
                if test_phase:
                    book.odd(part, "a record with the marker reused_from in a test run", where)
            faults = []
            if rid != f"{orbit}|{tag}|r{j}|k{k}":
                faults.append("id is not <orbit>|%s|r<rung>|k<k> of its own fields" % tag)
            in_plan = (orbit in mu_of and isinstance(j, int) and 0 <= j < len(ladder)
                       and isinstance(k, int) and 0 <= k < n_per
                       and (k_step is None or k % k_step == 0)
                       and (planned is None or (orbit, j) in planned))
            if not in_plan:
                counts["out_of_plan"] += 1
                book.odd(part, "a record of a neighbour that is not planned", where)
                continue
            if rec.get("rho") != ladder[j]:
                faults.append(f"rho {rec.get('rho')!r} is not rung {j} of the ladder ({ladder[j]!r})")
            if status != "error":
                if rec.get("tol") != tol:
                    faults.append(f"tol {rec.get('tol')!r} is not {tol!r}")
                if set((rec.get("horizons") or {}).keys()) != want_keys:
                    faults.append("horizons held: %s; expected: %s" % (
                        sorted((rec.get("horizons") or {}).keys(), key=str), sorted(want_keys, key=int)))
            for f in faults:
                counts["field_faults"] += 1
                book.odd(part, "record field: " + f, where)
            if status == "error":
                counts["error_lines"] += 1
                if (orbit, j, k) not in store:
                    store[(orbit, j, k)] = ("error", tuple("ERROR" for _ in horizons), None, None)
                continue
            ctx = {"mu": mu_of[orbit]} if mu_of[orbit] is not None else {}
            labels = []
            for h in horizons:
                lab, msg = label_at(LV2, rec, h, ctx)
                labels.append(lab)
                if msg:
                    book.note(part, f"{rid} at {h} periods: {lab}: {msg}")
            hf = (rec.get("horizons") or {}).get(str(final)) or {}
            e_final = hf.get("energy_err", rec.get("energy_err")) if hf.get("alive") else rec.get("energy_err")
            key = (orbit, j, k)
            if key in store and store[key][0] != "error":
                counts["repeated_ids"] += 1
                book.odd(part, "a second record line with a result for one neighbour (the last is used)",
                         where)
            store[key] = (status, tuple(labels), rec.get("level_shift"), e_final)
    for (orbit, j, k), v in store.items():
        if v[0] == "error":
            continue
        counts["records_with_a_result"] += 1
        for h, lab in zip(horizons, v[1]):
            d = counts["labels"][str(h)]
            d[lab] = d.get(lab, 0) + 1
    return store, counts


def has_result(entry):
    return entry is not None and entry[0] != "error"


def labelled(entry, idx):
    return has_result(entry) and entry[1][idx] not in NO_LABEL


def usable(entry, idxs):
    return has_result(entry) and all(entry[1][i] not in NO_LABEL for i in idxs)


def rung_counts(store, orbit, j, n_per, idx):
    """Counts of one rung at one horizon: n with a result, by label word, level shifts."""
    c = {"n": 0, "regular_near": 0, "regular_not_near": 0, "chaotic": 0, "unreliable": 0,
         "escape": 0, "close": 0, "steplimit": 0, "fail": 0, "no_label": 0}
    shifts = []
    for k in range(n_per):
        e = store.get((orbit, j, k))
        if not has_result(e):
            continue
        c["n"] += 1
        lab = e[1][idx]
        if lab in NO_LABEL:
            c["no_label"] += 1
        else:
            c[lab] += 1
        if isinstance(e[2], (int, float)):
            shifts.append(float(e[2]))
    return c, shifts


SHARE_INT_COLUMNS = (("n", "n"), ("n_regular_v2", "regular_near"), ("n_regular_near", "regular_near"),
                     ("n_regular_not_near", "regular_not_near"), ("n_chaotic", "chaotic"),
                     ("n_unreliable", "unreliable"), ("n_escape", "escape"), ("n_close", "close"),
                     ("n_steplimit", "steplimit"), ("n_fail", "fail"))


def compare_share_rows(book, part, subname, rows, set_name, expected, store, n_per, ladder,
                       complete_of):
    """rows: of a share table. expected: [(orbit, which, horizon, idx, [rung numbers])]."""
    table = {}
    for r in rows:
        key = (r.get("orbit_id"), r.get("which"), cell_int(r.get("horizon")), cell_int(r.get("rho_index")))
        if key in table:
            book.odd(part, f"{subname}: two rows for one orbit, horizon and rung",
                     {"orbit": key[0], "which": key[1], "horizon": key[2], "rung": key[3]})
        table[key] = r
    seen = set()
    for orbit, which, horizon, idx, rungs in expected:
        for j in rungs:
            key = (orbit, which, horizon, j)
            where = {"orbit": orbit, "which": which, "horizon": horizon, "rung": j}
            r = table.get(key)
            if r is None:
                if complete_of.get(orbit, False):
                    book.cmp(part, subname + ": rows", "row present", True, False, where)
                else:
                    book.note(part, f"{subname}: no row for {orbit}, {which}, rung {j}: the orbit "
                                    "is not complete in this pass (choice C7)")
                continue
            seen.add(key)
            c, shifts = rung_counts(store, orbit, j, n_per, idx)
            book.cmp(part, subname + ": whole numbers", "set", set_name, r.get("set"), where)
            book.cmp(part, subname + ": whole numbers", "rho", ladder[j], cell_float(r.get("rho")), where)
            for col, mine in SHARE_INT_COLUMNS:
                book.cmp(part, subname + ": whole numbers", col, c[mine], cell_int(r.get(col)), where)
            off = c["regular_near"] + c["regular_not_near"]
            book.cmp(part, subname + ": whole numbers", "n_regular_off", off,
                     cell_int(r.get("n_regular_off")), where)
            if c["n"]:
                book.cmp(part, subname + ": shares", "share_v2", c["regular_near"] / c["n"],
                         cell_float(r.get("share_v2")), where)
                book.cmp(part, subname + ": shares", "share_off", off / c["n"],
                         cell_float(r.get("share_off")), where)
            med, theirs = median(shifts), cell_float(r.get("level_shift_median"))
            book.cmp(part, subname + ": median level shift (extra, C18)", "level_shift_median", med,
                     theirs, where,
                     equal=(med == theirs) or (isinstance(med, float) and isinstance(theirs, float)
                                               and rel_diff(med, theirs) <= 1e-12))
    for key in table:
        if key not in seen and not any(key[0] == e[0] and key[1] == e[1] and key[2] == e[2] and key[3] in e[4]
                                       for e in expected):
            book.cmp(part, subname + ": rows", "row not expected", False, True,
                     {"orbit": key[0], "which": key[1], "horizon": key[2], "rung": key[3]})


def cmp_rho50(book, part, sub, what, mine, mine_code, theirs, theirs_code, where, stats):
    """Compares a measured radius and its code (choice C10)."""
    book.cmp(part, sub, what + " code", mine_code, theirs_code, where)
    if mine is None or theirs is None or not isinstance(theirs, float):
        book.cmp(part, sub, what, mine, theirs, where)
        return
    d = rel_diff(mine, theirs)
    stats["n"] += 1
    stats["not_equal_to_the_last_digit"] += int(mine != theirs)
    stats["largest_relative_difference"] = max(stats["largest_relative_difference"], d)
    book.cmp(part, sub, what, mine, theirs, where, equal=d <= 1e-9)


def last_stage(stages, name):
    hit = None
    for s in stages:
        if s.get("stage") == name:
            hit = s
    return hit


# ------------------------------------------------------------------------------------------------
# one set
# ------------------------------------------------------------------------------------------------

def seal_of_set(book, folder, set_name, plays, ladder_sel, cfg, manifest, sel, mu_csv):
    """Part 6 for one set: the nine lines of predictions.sha256."""
    out = {}
    path = folder / "predictions.sha256"
    lines = [ln.rstrip("\n") for ln in open(path)]
    body = [ln for ln in lines if ln.strip() and not ln.startswith("#")]
    comments = [ln for ln in lines if ln.startswith("#")]
    pairs = []
    for ln in body:
        sha, _, name = ln.partition("  ")
        pairs.append((sha, name))
    book.cmp("6", "seal: form", f"{set_name}: nine lines", len(pairs), 9, {"set": set_name})
    names = ["predictions.csv", "selection.json", "prediction_inputs_of_selected_orbits",
             "second_input.jsonl", "second_code.csv", "ladder", "experiments/132_round4_rule/r4_rule.py",
             "experiments/136_round4_second_code/code/r4second.py",
             "experiments/132_round4_rule/RULE_TEXT_ROUND4.md"]
    book.cmp("6", "seal: form", f"{set_name}: names and order of the nine lines",
             [n for _, n in pairs], names, {"set": set_name})
    given = dict((n, s) for s, n in pairs)
    for i in (1, 2, 4, 5):
        name = names[i - 1]
        f = folder / name
        mine = sha256_file(f) if f.exists() else None
        book.cmp("6", f"seal: lines 1, 2, 4, 5 against the files", f"{set_name}: line {i} ({name})",
                 mine, given.get(name), {"set": set_name})
    n_per, n_periods, mid = (cfg["neighbours"]["n_per_rung"], cfg["neighbours"]["n_periods"],
                             cfg["neighbours"]["mid"])
    digest6 = {}
    for s_name in dict.fromkeys((set_name, plays)):
        text = json.dumps({"set": s_name, "rho_ladder": ladder_sel, "n_neighbours": n_per,
                           "n_periods": n_periods, "mid": mid}, sort_keys=True) + "\n"
        digest6[s_name] = sha256_text(text)
    mine6 = digest6[set_name]
    if mine6 != given.get("ladder") and digest6.get(plays) == given.get("ladder"):
        book.note("6", f"{set_name}: line 6 of the seal equals the recipe with the name of the "
                       f"set that is played ({plays}), not with the name of the set")
        mine6 = digest6[plays]
    book.cmp("6", "seal: line 6 (ladder) formed again", f"{set_name}: line 6", mine6,
             given.get("ladder"), {"set": set_name})
    for i in (7, 8, 9):
        name = names[i - 1]
        f = ROOT / name
        mine = sha256_file(f) if f.exists() else None
        book.cmp("6", "seal: lines 7 to 9 against the files", f"{set_name}: line {i} ({name})",
                 mine, given.get(name), {"set": set_name})
        if manifest is not None:
            book.cmp("6", "seal: lines 7 to 9 against the manifest", f"{set_name}: line {i} ({name})",
                     manifest.get(name), given.get(name), {"set": set_name})
    # line 3 (choice C19)
    selected = [e for e in sel["entries"] if e.get("selected")]
    selected.sort(key=lambda e: e["selection_index"])
    prep, pred = {}, {}
    with open(folder / "prep.jsonl") as fh:
        for line in fh:
            if line.strip():
                row = json.loads(line)
                prep[row.get("id")] = {"orb": row.get("orb"), "twist": row.get("twist")}
    with open(folder / "predict.jsonl") as fh:
        for line in fh:
            if line.strip():
                row = json.loads(line)
                pred[row.get("id")] = {k: row.get(k) for k in ("K", "m_1", "m_2", "mu")}
    text, missing, mu_diff = [], [], 0
    for e in selected:
        oid = e["id"]
        if oid not in prep or oid not in pred or not isinstance(prep[oid]["orb"], dict):
            missing.append(oid)
            continue
        orb = {k: v for k, v in prep[oid]["orb"].items() if k != "cpu_per_period"}
        tw = prep[oid]["twist"] or {}
        twist = {k: tw[k] for k in ("status", "omega", "sigma", "tau", "action_unit") if k in tw}
        p = pred[oid]
        m = None if p["m_1"] is None or p["m_2"] is None else [p["m_1"], p["m_2"]]
        obj = {"id": oid, "orb": orb, "twist": twist, "K": p["K"], "m": m, "mu": p["mu"]}
        text.append(json.dumps(obj, sort_keys=True) + "\n")
        if oid in mu_csv and p["mu"] != mu_csv[oid]:
            mu_diff += 1
    if missing:
        book.odd("6", f"{set_name}: line 3 of the seal: selected orbits without a row in prep.jsonl "
                      f"or predict.jsonl: {missing[:5]}", {"set": set_name})
    book.cmp("6", "seal: line 3 (prediction inputs) formed again", f"{set_name}: line 3",
             sha256_text("".join(text)), given.get("prediction_inputs_of_selected_orbits"),
             {"set": set_name})
    book.cmp("6", "seal: mu of predictions.csv against mu of predict.jsonl",
             f"{set_name}: selected orbits whose two values of mu differ", mu_diff, 0, {"set": set_name})
    seal = sha256_text("".join(f"{s}  {n}\n" for s, n in pairs))
    in_comment = None
    for c in comments:
        if c.startswith("# seal"):
            in_comment = c.rsplit(" ", 1)[-1].strip()
    book.cmp("6", "seal: the seal against its own comment line", f"{set_name}: seal", seal, in_comment,
             {"set": set_name})
    out.update({"seal": seal, "lines": given})
    return out


def do_set(LV2, set_name, run, cfg, manifest, args, anchor, cost, proto_ladders, test_phase):
    book = Book()
    scfg = cfg["sets"][set_name]
    plays = scfg.get("plays", set_name)
    folder = run / set_name
    res = {"what_this_is": "raw-record pass of the independent recomputation (PROTOCOL_ROUND4.md 13.5)",
           "phase": cfg.get("phase"), "set": set_name, "plays": plays, "run_folder": rel(run),
           "version": VERSION, "no_prediction": NO_PREDICTION}
    if cfg.get("what_this_is"):
        res["rehearsal"] = cfg["what_this_is"]
    if not folder.is_dir():
        book.odd("2", "the folder of the set does not exist", {"set": set_name})
        return res, book
    if (folder / "not_run.json").exists():
        nr = read_json(folder / "not_run.json")
        others = sorted(p.name for p in folder.iterdir() if p.name != "not_run.json")
        res["not_run"] = {"why": nr.get("why"), "text": nr.get("text"), "other_files_in_the_folder": others}
        book.cmp("2", "a set that is not run", "files beside not_run.json", others, [], {"set": set_name})
        book.cmp("6", "anchor: sets that are not run", f"{set_name} listed by the anchor",
                 set_name in (anchor.get("sets_not_run") or {}), True, {"set": set_name})
        return res, book

    n_per = cfg["neighbours"]["n_per_rung"]
    n_periods, mid = cfg["neighbours"]["n_periods"], cfg["neighbours"]["mid"]
    k_step, tol_re = cfg["recheck_tol"]["k_step"], cfg["recheck_tol"]["tol"]
    main_h = [mid, n_periods]
    I_MID, I_FIN = 0, 1
    hcfg = scfg.get("horizon")
    res["inputs"] = {}

    # ---- sealed files that the pass reads: the selection, the ladder, mu --------------------
    sel = read_json(folder / "selection.json")
    selected = sorted((e for e in sel["entries"] if e.get("selected")), key=lambda e: e["selection_index"])
    orbits = [e["id"] for e in selected]
    ladder_sel = list(sel["ladder"]["rho_ladder"])
    _, prows = read_columns(folder / "predictions.csv", PREDICTIONS_COLUMNS)
    mu_of = {}
    for r in prows:
        v = cell_float(r.get("mu"))
        if not isinstance(v, float) or not math.isfinite(v) or v <= 0.0:
            book.odd("1", "predictions.csv holds no positive finite mu for a selected orbit; its labels are "
                          "formed without the comparison of the stored span", {"orbit": r.get("orbit_id")})
            v = None
        mu_of[r["orbit_id"]] = v
    book.cmp("2", "selection", "orbits of predictions.csv in the order of selection.json",
             [r["orbit_id"] for r in prows], orbits, {"set": set_name})
    book.cmp("2", "selection", "n_selected of selection.json", len(orbits), sel.get("n_selected"),
             {"set": set_name})
    res["n_orbits"] = len(orbits)

    # ---- part 6, the seal of the set ----------------------------------------------------------
    seal = seal_of_set(book, folder, set_name, plays, ladder_sel, cfg, manifest, sel, mu_of)
    res["seal"] = seal["seal"]
    book.cmp("6", "anchor: seals", f"seal of {set_name} in seals_anchor.json", seal["seal"],
             (anchor.get("seals") or {}).get(set_name), {"set": set_name})
    if args.logbook_text is not None:
        book.cmp("6", "logbook: registering lines", f"line 'ROUND4 SEAL {set_name}: <seal>' in the logbook",
                 f"ROUND4 SEAL {set_name}: {seal['seal']}" in args.logbook_text, True, {"set": set_name})

    # ---- the ladder and the number of neighbours per rung -------------------------------------
    lcfg = scfg.get("ladder") or {}
    ladder = ladder_sel
    res["ladder"] = {"rungs": len(ladder), "rho_ladder": ladder, "source_in_the_config": lcfg.get("source"),
                     "n_neighbours_per_rung": n_per}
    if lcfg.get("rho_ladder") is not None:
        book.cmp("2", "ladder", "ladder of selection.json against the config", ladder_sel,
                 list(lcfg["rho_ladder"]), {"set": set_name})
    else:
        book.note("2", f"the config names a ladder file for {set_name}; this pass does not open it (choice C17)")
        if plays not in proto_ladders:
            book.odd("2", "no ladder in the config and no row in protocol section 4.5", {"set": set_name})
    if test_phase or lcfg.get("rho_ladder") is None:
        if plays in proto_ladders:
            pl = proto_ladders[plays]
            close = len(pl) == len(ladder_sel) and all(rel_diff(float(a), float(b)) <= 1e-12
                                                       for a, b in zip(ladder_sel, pl))
            if close and pl != ladder_sel:
                book.note("2", "the ladder of selection.json equals the table of protocol section 4.5 to a "
                               "relative 1e-12 and not to the last digit at the rungs "
                               f"{[j for j, (a, b) in enumerate(zip(ladder_sel, pl)) if a != b]}")
            book.cmp("2", "ladder", "ladder of selection.json against protocol section 4.5 (C17)", ladder_sel,
                     pl, {"set": set_name}, equal=close)
    meta = read_json(folder / "tables_meta.json") if (folder / "tables_meta.json").exists() else None
    if meta is None:
        book.odd("2", "tables_meta.json does not exist", {"set": set_name})
        meta = {}
    else:
        book.cmp("2", "ladder", "rho_ladder of tables_meta.json", ladder_sel, meta.get("rho_ladder"),
                 {"set": set_name})
        book.cmp("2", "ladder", "n_neighbours_per_rung of tables_meta.json against the config", n_per,
                 meta.get("n_neighbours_per_rung"), {"set": set_name})
        book.cmp("6", "tables_meta.json: seal and anchor", "seal", seal["seal"], meta.get("seal"),
                 {"set": set_name})
        book.cmp("6", "tables_meta.json: seal and anchor", "the nine checksums", seal["lines"],
                 meta.get("seal_checksums"), {"set": set_name})
        book.cmp("6", "tables_meta.json: seal and anchor", "anchor_sha256", args.anchor_sha,
                 meta.get("anchor_sha256"), {"set": set_name})
    if not all(ladder[i] < ladder[i + 1] for i in range(len(ladder) - 1)):
        book.odd("2", "the ladder does not go up", {"set": set_name})
    stages = read_jsonl_small(folder / "stages.jsonl") if (folder / "stages.jsonl").exists() else []

    # ---- part 1: the label of every main record and re-check record ----------------------------
    files = {}
    for stage in ("neighbours", "recheck"):
        files[stage] = folder / JOB_FILES[stage][0]
        if not files[stage].exists():
            book.odd("1", f"{JOB_FILES[stage][0]} does not exist", {"set": set_name})
    res["records"] = {}
    main, cm = ({}, None)
    if files["neighbours"].exists():
        main, cm = stream_records(LV2, files["neighbours"], "iso", main_h, mu_of, ladder, n_per,
                                  MAIN_TOL, book, "1", test_phase=test_phase)
        res["records"]["neighbours.jsonl"] = cm
    re, cr = ({}, None)
    if files["recheck"].exists():
        re, cr = stream_records(LV2, files["recheck"], "tol", main_h, mu_of, ladder, n_per, tol_re,
                                book, "1", k_step=k_step, test_phase=test_phase)
        res["records"]["recheck_tol.jsonl"] = cr

    # ---- part 2: planned, with a record, regular; completeness --------------------------------
    per_orbit, complete_of, complete_final_only = {}, {}, {}
    for o in orbits:
        found = lin_err = 0
        ok_both = ok_final = True
        rows = []
        for j in range(len(ladder)):
            with_rec = reg_f = reg_m = 0
            for k in range(n_per):
                e = main.get((o, j, k))
                if not has_result(e):
                    ok_both = ok_final = False
                    continue
                with_rec += 1
                bad_m, bad_f = e[1][I_MID] in NO_LABEL, e[1][I_FIN] in NO_LABEL
                if bad_m or bad_f:
                    lin_err += 1
                    ok_both = False
                if bad_f:
                    ok_final = False
                reg_f += int(e[1][I_FIN] == REGULAR)
                reg_m += int(e[1][I_MID] == REGULAR)
            found += with_rec
            rows.append({"rung": j, "rho": ladder[j], "planned": n_per, "with_a_record": with_rec,
                         "regular_2000" if n_periods == 2000 else f"regular_{n_periods}": reg_f,
                         "regular_1000" if mid == 1000 else f"regular_{mid}": reg_m})
        complete_of[o], complete_final_only[o] = ok_both, ok_final
        per_orbit[o] = {"expected": len(ladder) * n_per, "found": found, "linear_errors": lin_err,
                        "complete": int(ok_both), "rungs": rows}
    res["complete"] = {"orbits": len(orbits), "complete": sum(complete_of.values()),
                       "not_complete": [o for o in orbits if not complete_of[o]],
                       "orbits_where_the_reading_at_2000_only_differs":
                           [o for o in orbits if complete_of[o] != complete_final_only[o]]}

    share_path = folder / "share_curves.csv"
    if share_path.exists():
        with open(share_path, newline="") as fh:
            srows = list(csv.DictReader(fh))
        expected = []
        for o in orbits:
            expected.append((o, "final", n_periods, I_FIN, list(range(len(ladder)))))
            expected.append((o, "half", mid, I_MID, list(range(len(ladder)))))
        compare_share_rows(book, "2", "share_curves.csv", srows, set_name, expected, main, n_per, ladder,
                           complete_of)
    else:
        book.odd("2", "share_curves.csv does not exist", {"set": set_name})

    # ---- orbit_table.csv: counts, completeness (part 2), radii (part 3), re-check (part 4) -----
    tail_above = cfg["flags"]["tail_share_at_top_rung_above"]
    level, factor = cfg["rho50"]["level"], cfg["rho50"]["censor_factor"]
    rho = {}
    for o in orbits:
        if not complete_of[o]:
            rho[o] = None
            continue
        sh_f = [r["regular_2000" if n_periods == 2000 else f"regular_{n_periods}"] / n_per
                for r in per_orbit[o]["rungs"]]
        sh_m = [r["regular_1000" if mid == 1000 else f"regular_{mid}"] / n_per for r in per_orbit[o]["rungs"]]
        rf, cf, pf = rho50_rule(ladder, sh_f, level, factor)
        rm, cmid, _ = rho50_rule(ladder, sh_m, level, factor)
        tail, recross = flags_rule(sh_f, cf, pf, tail_above, level)
        rho[o] = {"final": rf, "code_final": cf, "pair": pf, "half": rm, "code_half": cmid, "tail": tail,
                  "recrossing": recross, "shares_final": sh_f, "shares_half": sh_m}
        per_orbit[o].update({"rho50_final": rf, "rho50_code_final": cf, "rho50_half": rm,
                             "rho50_code_half": cmid, "tail": tail, "recrossing": recross,
                             "crossing_pair": list(pf) if pf else None})
    # the re-check (part 4)
    recheck = {}
    tot_re = tot_changed = tot_changed_mid = planned_re = 0
    for o in orbits:
        n_re = n_ch = n_ch_mid = 0
        for j in range(len(ladder)):
            for k in range(0, n_per, k_step):
                planned_re += 1
                a, b = main.get((o, j, k)), re.get((o, j, k))
                if labelled(a, I_FIN) and labelled(b, I_FIN):
                    n_re += 1
                    if (a[1][I_FIN] == REGULAR) != (b[1][I_FIN] == REGULAR):
                        n_ch += 1
                        book.note("4", f"label changes between regular and not regular at {n_periods} "
                                       f"periods: {o}, rung {j}, k {k}: main {a[1][I_FIN]}, re-check {b[1][I_FIN]}")
                if labelled(a, I_MID) and labelled(b, I_MID):
                    n_ch_mid += int((a[1][I_MID] == REGULAR) != (b[1][I_MID] == REGULAR))
        recheck[o] = (n_re, n_ch)
        per_orbit[o]["n_recheck"], per_orbit[o]["n_recheck_label_changed"] = n_re, n_ch
        tot_re += n_re
        tot_changed += n_ch
        tot_changed_mid += n_ch_mid
    tot_re_c = sum(recheck[o][0] for o in orbits if complete_of[o])
    tot_changed_c = sum(recheck[o][1] for o in orbits if complete_of[o])
    res["recheck"] = {"planned": planned_re, "neighbours": tot_re, "labels_changed": tot_changed,
                      "neighbours_of_complete_orbits": tot_re_c, "labels_changed_of_complete_orbits": tot_changed_c,
                      f"labels_changed_at_{mid}_periods_no_table_holds_this": tot_changed_mid}

    rho_stats = {"n": 0, "not_equal_to_the_last_digit": 0, "largest_relative_difference": 0.0}
    ot_path = folder / "orbit_table.csv"
    if ot_path.exists():
        _, trows = read_columns(ot_path, ORBIT_TABLE_COLUMNS, ORBIT_TABLE_PREFIXES)
        book.cmp("2", "orbit_table.csv: rows", "orbits in the order of the selection",
                 [r.get("orbit_id") for r in trows], orbits, {"set": set_name})
        by_id = {r.get("orbit_id"): r for r in trows}
        for o in orbits:
            r = by_id.get(o)
            if r is None:
                continue
            w = {"orbit": o}
            p = per_orbit[o]
            book.cmp("2", "orbit_table.csv: counts", "n_neighbours_expected", p["expected"],
                     cell_int(r.get("n_neighbours_expected")), w)
            book.cmp("2", "orbit_table.csv: counts", "n_neighbours_found", p["found"],
                     cell_int(r.get("n_neighbours_found")), w)
            book.cmp("2", "orbit_table.csv: counts", "n_linear_errors", p["linear_errors"],
                     cell_int(r.get("n_linear_errors")), w)
            book.cmp("2", "orbit_table.csv: complete", "complete", p["complete"], cell_int(r.get("complete")), w)
            for j in range(len(ladder)):
                wj = {"orbit": o, "rung": j}
                row = p["rungs"][j]
                reg_f = row["regular_2000" if n_periods == 2000 else f"regular_{n_periods}"]
                reg_m = row["regular_1000" if mid == 1000 else f"regular_{mid}"]
                if complete_of[o]:
                    book.cmp("2", "orbit_table.csv: whole numbers per rung", "n_regular_v2_final", reg_f,
                             cell_int(r.get(f"n_regular_v2_final_r{j:02d}")), wj)
                    book.cmp("2", "orbit_table.csv: whole numbers per rung", "n", row["with_a_record"],
                             cell_int(r.get(f"n_r{j:02d}")), wj)
                    book.cmp("2", "orbit_table.csv: shares per rung", "share_v2_final", reg_f / n_per,
                             cell_float(r.get(f"share_v2_final_r{j:02d}")), wj)
                    book.cmp("2", "orbit_table.csv: shares per rung", "share_v2_half", reg_m / n_per,
                             cell_float(r.get(f"share_v2_half_r{j:02d}")), wj)
                else:
                    book.cmp("2", "orbit_table.csv: shares per rung", "share_v2_final of an orbit that is not complete",
                             None, cell_float(r.get(f"share_v2_final_r{j:02d}")), wj)
                    book.cmp("2", "orbit_table.csv: shares per rung", "share_v2_half of an orbit that is not complete",
                             None, cell_float(r.get(f"share_v2_half_r{j:02d}")), wj)
            q = rho[o]
            if q is None:
                for col in ("rho50_v2_final", "rho50_code_v2_final", "rho50_v2_half", "rho50_code_v2_half",
                            "tail", "recrossing"):
                    book.cmp("3", "orbit_table.csv: an orbit that is not complete", col, None,
                             cell_float(r.get(col)), w)
            else:
                cmp_rho50(book, "3", "orbit_table.csv: rho_50 at %d periods" % n_periods, "rho50_v2_final",
                          q["final"], q["code_final"], cell_float(r.get("rho50_v2_final")),
                          cell_int(r.get("rho50_code_v2_final")), w, rho_stats)
                cmp_rho50(book, "3", "orbit_table.csv: rho_50 at %d periods" % mid, "rho50_v2_half",
                          q["half"], q["code_half"], cell_float(r.get("rho50_v2_half")),
                          cell_int(r.get("rho50_code_v2_half")), w, rho_stats)
                book.cmp("3", "orbit_table.csv: flags", "tail", q["tail"], cell_int(r.get("tail")), w)
                book.cmp("3", "orbit_table.csv: flags", "recrossing", q["recrossing"],
                         cell_int(r.get("recrossing")), w)
            if complete_of[o]:
                book.cmp("4", "orbit_table.csv: re-check", "n_recheck", recheck[o][0],
                         cell_int(r.get("n_recheck")), w)
                book.cmp("4", "orbit_table.csv: re-check", "n_recheck_label_changed", recheck[o][1],
                         cell_int(r.get("n_recheck_label_changed")), w)
            else:
                for col in ("n_recheck", "n_recheck_label_changed"):
                    book.cmp("4", "orbit_table.csv: re-check", col + " of an orbit that is not complete", None,
                             cell_int(r.get(col)), w)
                book.note("4", f"{o} is not complete: this pass counts {recheck[o][0]} re-checked neighbours and "
                               f"{recheck[o][1]} labels that change; the cells of the table are expected empty")
    else:
        book.odd("2", "orbit_table.csv does not exist", {"set": set_name})
    codes = {}
    for o in orbits:
        if rho[o] is not None:
            c = str(rho[o]["code_final"])
            codes[c] = codes.get(c, 0) + 1
    res["rho50_code_counts_final"] = codes

    # ---- stage logs and tables_meta.json -------------------------------------------------------
    w = {"set": set_name}
    st = last_stage(stages, "tables")
    for name, src in (("tables_meta.json", meta), ("stages.jsonl, stage tables", (st or {}).get("info"))):
        if not src:
            book.odd("2", f"{name}: not found", w)
            continue
        book.cmp("2", "stage counts: orbits and complete orbits", f"{name}: n_orbits", len(orbits),
                 src.get("n_orbits"), w)
        book.cmp("2", "stage counts: orbits and complete orbits", f"{name}: n_complete",
                 sum(complete_of.values()), src.get("n_complete"), w)
        book.cmp("3", "stage counts: codes of rho_50", f"{name}: rho50_code_counts_v2_final", codes,
                 src.get("rho50_code_counts_v2_final"), w)
        rc = src.get("recheck") or {}
        book.cmp("4", "stage counts: re-check", f"{name}: neighbours (complete orbits)", tot_re_c,
                 rc.get("neighbours"), w)
        book.cmp("4", "stage counts: re-check", f"{name}: labels_changed (complete orbits)", tot_changed_c,
                 rc.get("labels_changed"), w)
    if st and ot_path.exists() and share_path.exists():
        info = st.get("info") or {}
        h_ot, h_sc = sha256_file(ot_path), sha256_file(share_path)
        res["inputs"]["orbit_table.csv"], res["inputs"]["share_curves.csv"] = h_ot, h_sc
        book.cmp("6", "tables: checksums of the stage log and of tables_meta.json", "orbit_table.csv (stages.jsonl)",
                 h_ot, info.get("orbit_table_sha256"), w)
        book.cmp("6", "tables: checksums of the stage log and of tables_meta.json", "share_curves.csv (stages.jsonl)",
                 h_sc, info.get("share_curves_sha256"), w)
        book.cmp("6", "tables: checksums of the stage log and of tables_meta.json", "orbit_table.csv (tables_meta.json)",
                 h_ot, (meta.get("sha256") or {}).get("orbit_table.csv"), w)
        book.cmp("6", "tables: checksums of the stage log and of tables_meta.json", "share_curves.csv (tables_meta.json)",
                 h_sc, (meta.get("sha256") or {}).get("share_curves.csv"), w)
    for stage, counts, jobs in (("neighbours", cm, len(orbits) * len(ladder) * n_per),
                                ("recheck", cr, planned_re)):
        s = last_stage(stages, stage)
        if not s or counts is None:
            book.odd("2", f"stages.jsonl: no line of stage {stage}", w)
            continue
        info = s.get("info") or {}
        book.cmp("2", "stage counts: job stages", f"{stage}: jobs (planned)", jobs, info.get("jobs"), w)
        book.cmp("2", "stage counts: job stages", f"{stage}: status_counts", counts["status"],
                 info.get("status_counts"), w)
        book.cmp("2", "stage counts: job stages", f"{stage}: orbits", len(orbits), info.get("orbits"), w)
        book.cmp("2", "stage counts: job stages", f"{stage}: linear_errors (records with the field linear_error)",
                 counts["records_with_the_field_linear_error"], info.get("linear_errors"), w)

    # ---- the horizon part ----------------------------------------------------------------------
    res["horizon"] = None
    if hcfg and args.main_only:
        book.note("5", "option --main-only: the long-run files, the horizon plan and the horizon tables "
                       "of this set were not opened")
        res["horizon"] = {"not_opened": "--main-only"}
    elif hcfg:
        res["horizon"] = horizon_of_set(LV2, book, folder, set_name, plays, cfg, hcfg, sel, orbits, ladder,
                                        n_per, mu_of, main, rho, complete_of, cost, stages, rho_stats,
                                        args, test_phase)
    else:
        present = [f for f in ("horizon_plan.json", "neighbours_long.jsonl", "recheck_long.jsonl",
                               "horizon_table.csv", "horizon_neighbours.csv", "share_curves_long.csv")
                   if (folder / f).exists()]
        book.cmp("5", "a set without a horizon list", "horizon files in the folder", present, [], w)
    res["rho50_comparison"] = rho_stats
    res["orbits"] = per_orbit
    return res, book


def horizon_of_set(LV2, book, folder, set_name, plays, cfg, hcfg, sel, orbits, ladder, n_per, mu_of,
                   main, rho, complete_of, cost, stages, rho_stats, args, test_phase):
    out = {}
    w = {"set": set_name}
    horizons = list(hcfg["horizons"])
    n_periods = cfg["neighbours"]["n_periods"]
    k_step, tol_re = cfg["recheck_tol"]["k_step"], cfg["recheck_tol"]["tol"]
    level, factor = cfg["rho50"]["level"], cfg["rho50"]["censor_factor"]
    hz = cfg["horizon"]
    I_MAIN_FIN = 1
    if horizons[0] != n_periods:
        book.odd("5", f"the first horizon of the long runs is {horizons[0]}, not {n_periods}", w)
    all_idx = list(range(len(horizons)))
    first_n = (cost.get("horizon_first_n") or {}).get(plays) if cost else None
    if first_n is None:
        first_n = hcfg.get("first_n")
        book.note("2", f"horizon_first_n of {plays} taken from the config: the cost file has no entry")
    hlist = list(sel.get("horizon_list") or [])
    in_force = hlist[:first_n]
    out.update({"horizons": horizons, "horizon_list_of_the_selection": len(hlist), "first_n_in_force": first_n,
                "orbits_in_force": in_force})
    # the plan formed again (choice C12)
    mine_plan = {}
    for rank, o in enumerate(hlist):
        q = rho.get(o)
        if o not in rho:
            book.odd("2", "an orbit of the horizon list that is not selected", {"orbit": o})
            continue
        if q is None or q["code_final"] != 0:
            mine_plan[o] = {"rank": rank, "planned": False, "rungs": []}
            continue
        rungs = plan_rule(ladder, q["final"], q["pair"], hz["window_decades_below"],
                          hz["window_decades_above"], hz["max_nearest_rungs"])
        mine_plan[o] = {"rank": rank, "planned": True, "rungs": rungs, "pair": list(q["pair"]),
                        "rho50_main": q["final"]}
    plan_path = folder / "horizon_plan.json"
    plan_rows = {}
    if not plan_path.exists():
        book.odd("2", "horizon_plan.json does not exist", w)
    else:
        plan = read_json(plan_path)
        out["horizon_plan_sha256"] = sha256_file(plan_path)
        if args.logbook_text is not None:
            book.cmp("6", "logbook: plan and cost files", f"SHA-256 of {set_name}/horizon_plan.json in the logbook",
                     out["horizon_plan_sha256"] in args.logbook_text, True, w)
        st = last_stage(stages, "horizon_plan")
        if st:
            book.cmp("6", "tables: checksums of the stage log and of tables_meta.json",
                     "horizon_plan.json (stages.jsonl)", out["horizon_plan_sha256"],
                     (st.get("info") or {}).get("horizon_plan_sha256"), w)
        book.cmp("2", "horizon_plan.json", "horizons", horizons, plan.get("horizons"), w)
        book.cmp("2", "horizon_plan.json", "n_periods_long", hcfg.get("n_periods"), plan.get("n_periods_long"), w)
        prow = plan.get("orbits") or []
        book.cmp("2", "horizon_plan.json", "orbits in the order of the horizon list",
                 [p.get("id") for p in prow], [o for o in hlist if o in mine_plan][:len(prow)], w)
        book.note("2", f"horizon_plan.json holds {len(prow)} orbits; the horizon list of selection.json "
                       f"holds {len(hlist)}; in force: {first_n}")
        for p in prow:
            o = p.get("id")
            plan_rows[o] = p
            m = mine_plan.get(o)
            wo = {"orbit": o}
            if m is None:
                continue
            book.cmp("2", "horizon_plan.json", "rank", m["rank"], p.get("rank"), wo)
            book.cmp("2", "horizon_plan.json", "planned", m["planned"], p.get("planned"), wo)
            book.cmp("2", "horizon_plan.json", "planned rungs formed again (protocol 10.1)", m["rungs"],
                     list(p.get("rungs") or []), wo)
            q = rho.get(o)
            if m["planned"]:
                book.cmp("2", "horizon_plan.json", "crossing_pair", m["pair"], p.get("crossing_pair"), wo)
                book.cmp("2", "horizon_plan.json", "lowest_planned_rho", ladder[m["rungs"][0]],
                         p.get("lowest_planned_rho"), wo)
                book.cmp("2", "horizon_plan.json", "top_planned_rho", ladder[m["rungs"][-1]],
                         p.get("top_planned_rho"), wo)
                # the same rule with the rho_50 that the plan file itself holds
                if isinstance(p.get("rho50_main"), float) and p.get("rho50_main") != q["final"]:
                    alt = plan_rule(ladder, p["rho50_main"], q["pair"], hz["window_decades_below"],
                                    hz["window_decades_above"], hz["max_nearest_rungs"])
                    if alt != m["rungs"]:
                        book.note("2", f"{o}: the rung plan differs between the rho_50 of this pass "
                                       f"({q['final']!r}) and that of the plan file ({p['rho50_main']!r}): "
                                       f"{m['rungs']} against {alt}")
            if q is not None:
                cmp_rho50(book, "3", "horizon_plan.json: rho_50 of the main runs", "rho50_main", q["final"],
                          q["code_final"], p.get("rho50_main"), p.get("code_main"), wo, rho_stats)
    planned = {}
    for o in in_force:
        p = plan_rows.get(o)
        if p and p.get("planned"):
            for j in p.get("rungs") or []:
                planned[(o, j)] = True
    planned_orbits = [o for o in in_force if plan_rows.get(o, {}).get("planned")]
    out["orbits_planned"] = len(planned_orbits)
    out["long_runs_planned"] = len(planned) * n_per

    # the long records (part 1) and their re-check
    longs, cl, relong, crl = {}, None, {}, None
    lp, rp = folder / JOB_FILES["long"][0], folder / JOB_FILES["recheck_long"][0]
    if lp.exists():
        longs, cl = stream_records(LV2, lp, "long", horizons, mu_of, ladder, n_per, MAIN_TOL, book, "1",
                                   planned=planned, test_phase=test_phase)
    elif planned:
        book.odd("1", "neighbours_long.jsonl does not exist", w)
    if rp.exists():
        relong, crl = stream_records(LV2, rp, "longtol", horizons, mu_of, ladder, n_per, tol_re, book, "1",
                                     k_step=k_step, planned=planned, test_phase=test_phase)
    elif planned:
        book.odd("1", "recheck_long.jsonl does not exist", w)
    out["records"] = {"neighbours_long.jsonl": cl, "recheck_long.jsonl": crl}
    # rungs that hold long records against the plan
    for o in planned_orbits:
        held = sorted({j for (oo, j, k) in longs if oo == o})
        book.cmp("2", "horizon_plan.json", "rungs that hold long records", held,
                 sorted(plan_rows[o].get("rungs") or []), {"orbit": o})
    for stage, counts, jobs in (("long", cl, len(planned) * n_per),
                                ("recheck_long", crl, len(planned) * len(range(0, n_per, k_step)))):
        s = last_stage(stages, stage)
        if not s or counts is None:
            if planned:
                book.odd("2", f"stages.jsonl: no line of stage {stage}, or no record file", w)
            continue
        info = s.get("info") or {}
        book.cmp("2", "stage counts: job stages", f"{stage}: jobs (planned)", jobs, info.get("jobs"), w)
        book.cmp("2", "stage counts: job stages", f"{stage}: status_counts", counts["status"],
                 info.get("status_counts"), w)
        book.cmp("2", "stage counts: job stages", f"{stage}: orbits", len(planned_orbits), info.get("orbits"), w)
        book.cmp("2", "stage counts: job stages", f"{stage}: linear_errors (records with the field linear_error)",
                 counts["records_with_the_field_linear_error"], info.get("linear_errors"), w)

    # per orbit: completeness, shares, rho_50 per horizon, the labels at the main horizon
    per, complete_long = {}, {}
    tot = {"compared": 0, "differ": 0, "words": 0, "listed": 0, "complete_long": 0, "recheck": 0,
           "recheck_changed": 0}
    for o in in_force:
        p = plan_rows.get(o) or {}
        rungs = sorted(p.get("rungs") or []) if p.get("planned") else []
        found = compared = differ = words = 0
        ok = bool(rungs)
        for j in rungs:
            for k in range(n_per):
                e, m = longs.get((o, j, k)), main.get((o, j, k))
                if has_result(e):
                    found += 1
                if not usable(e, all_idx):
                    ok = False
                if labelled(e, 0) and labelled(m, I_MAIN_FIN):
                    compared += 1
                    a, b = e[1][0], m[1][I_MAIN_FIN]
                    if (a == REGULAR) != (b == REGULAR):
                        differ += 1
                        book.note("5", f"label at {n_periods} periods differs between the long run and the "
                                       f"main run: {o}, rung {j}, k {k}: long {a}, main {b}")
                    elif a != b:
                        words += 1
                        book.note("5", f"label word at {n_periods} periods differs, both not regular: "
                                       f"{o}, rung {j}, k {k}: long {a}, main {b}")
        complete_long[o] = ok
        row = {"planned": int(bool(p.get("planned"))), "rungs": rungs, "n_long_expected": len(rungs) * n_per,
               "n_long_found": found, "complete_long": int(ok), "labels_2000_compared": compared,
               "labels_2000_differ": differ, "label_words_2000_differ": words,
               "label_words_2000_differ_is": "both labels not regular and the words differ (protocol 10.2 (d))",
               "scored": int(ok),
               "rho50": {}, "shares": {}}
        if ok:
            lad = [ladder[j] for j in rungs]
            for i, h in enumerate(horizons):
                sh = [sum(1 for k in range(n_per) if longs[(o, j, k)][1][i] == REGULAR) / n_per for j in rungs]
                r, c, _ = rho50_rule(lad, sh, level, factor)
                row["rho50"][str(h)] = [r, c]
                row["shares"][str(h)] = [round(s * n_per) for s in sh]
        per[o] = row
        tot["compared"] += compared
        tot["differ"] += differ
        tot["words"] += words
        tot["listed"] += len(rungs) * n_per
        tot["complete_long"] += int(ok)
    out["orbits"] = per
    out["totals"] = tot

    # share_curves_long.csv
    scl = folder / "share_curves_long.csv"
    if scl.exists():
        with open(scl, newline="") as fh:
            lrows = list(csv.DictReader(fh))
        expected = [(o, "long", h, i, per[o]["rungs"]) for o in in_force for i, h in enumerate(horizons)]
        compare_share_rows(book, "2", "share_curves_long.csv", lrows, set_name, expected, longs, n_per, ladder,
                           complete_long)
    elif planned:
        book.odd("2", "share_curves_long.csv does not exist", w)

    # horizon_table.csv
    ht = folder / "horizon_table.csv"
    if ht.exists():
        _, hrows = read_columns(ht, HORIZON_TABLE_COLUMNS, HORIZON_TABLE_PREFIXES)
        book.cmp("2", "horizon_table.csv: rows", "orbits of the horizon list in force, in order",
                 [r.get("orbit_id") for r in hrows], in_force, w)
        for r in hrows:
            o = r.get("orbit_id")
            if o not in per:
                continue
            wo = {"orbit": o}
            m = per[o]
            book.cmp("2", "horizon_table.csv: plan and counts", "rank", (mine_plan.get(o) or {}).get("rank"),
                     cell_int(r.get("rank")), wo)
            book.cmp("2", "horizon_table.csv: plan and counts", "planned",
                     int((mine_plan.get(o) or {}).get("planned", False)), cell_int(r.get("planned")), wo)
            def count_cell(part, sub, name, mine, what=None):
                theirs = cell_int(r.get(name))
                book.cmp(part, sub, what or name, mine, theirs, wo,
                         equal=(mine == theirs) or (not m["planned"] and mine == 0 and theirs is None))
            count_cell("2", "horizon_table.csv: plan and counts", "n_long_expected", m["n_long_expected"])
            count_cell("2", "horizon_table.csv: plan and counts", "n_long_found", m["n_long_found"])
            count_cell("2", "horizon_table.csv: plan and counts", "complete_long", m["complete_long"])
            if "scored" in r:
                count_cell("2", "horizon_table.csv: plan and counts", "scored", m["scored"])
            book.cmp("2", "horizon_table.csv: plan and counts", "n_rungs", len(m["rungs"]) if m["rungs"] else None,
                     cell_int(r.get("n_rungs")) or None, wo)
            book.cmp("2", "horizon_table.csv: plan and counts", "lowest_planned_rho",
                     ladder[m["rungs"][0]] if m["rungs"] else None, cell_float(r.get("lowest_planned_rho")), wo)
            book.cmp("2", "horizon_table.csv: plan and counts", "top_planned_rho",
                     ladder[m["rungs"][-1]] if m["rungs"] else None, cell_float(r.get("top_planned_rho")), wo)
            count_cell("5", "horizon_table.csv: labels at the main horizon", "labels_2000_compared",
                       m["labels_2000_compared"])
            count_cell("5", "horizon_table.csv: labels at the main horizon", "labels_2000_differ",
                       m["labels_2000_differ"])
            if "label_words_2000_differ" in r:
                count_cell("5", "horizon_table.csv: labels at the main horizon", "label_words_2000_differ",
                           m["labels_2000_differ"] + m["label_words_2000_differ"],
                           "label_words_2000_differ (labels_2000_differ + words that differ, both not regular)")
            for h in horizons:
                mine = m["rho50"].get(str(h))
                theirs, tcode = cell_float(r.get(f"rho50_{h}")), cell_int(r.get(f"rho50_code_{h}"))
                if mine is None:
                    book.cmp("3", "horizon_table.csv: rho_50 per horizon", f"rho50_{h} of an orbit that is not "
                             "complete over its long runs", None, theirs, wo)
                    book.cmp("3", "horizon_table.csv: rho_50 per horizon", f"rho50_code_{h} of an orbit that is "
                             "not complete over its long runs", None, tcode, wo)
                else:
                    cmp_rho50(book, "3", "horizon_table.csv: rho_50 per horizon", f"rho50_{h}", mine[0], mine[1],
                              theirs, tcode, wo, rho_stats)
            q = rho.get(o)
            if q is not None:
                cmp_rho50(book, "3", "horizon_table.csv: rho_50 of the main runs", "rho50_main", q["final"],
                          q["code_final"], cell_float(r.get("rho50_main")), cell_int(r.get("code_main")), wo,
                          rho_stats)
            else:
                book.cmp("3", "horizon_table.csv: rho_50 of the main runs", "rho50_main of an orbit that is "
                         "not complete", None, cell_float(r.get("rho50_main")), wo)
    elif in_force:
        book.odd("2", "horizon_table.csv does not exist", w)

    # horizon_neighbours.csv (part 5)
    final_i = len(horizons) - 1
    emax = LV2.ENERGY_MAX
    hn = folder / "horizon_neighbours.csv"
    n_re = n_re_changed = 0
    if hn.exists():
        with open(hn, newline="") as fh:
            nrows = list(csv.DictReader(fh))
        table = {}
        for r in nrows:
            key = (r.get("orbit_id"), cell_int(r.get("rho_index")), cell_int(r.get("k")))
            if key in table:
                book.odd("5", "horizon_neighbours.csv: two rows for one neighbour",
                         {"orbit": key[0], "rung": key[1], "k": key[2]})
            table[key] = r
        book.cmp("5", "horizon_neighbours.csv: rows", "number of rows (one per planned long run)", len(planned) * n_per,
                 len(nrows), w)
        for (o, j) in sorted(planned, key=lambda t: (in_force.index(t[0]), t[1])):
            for k in range(n_per):
                wk = {"orbit": o, "rung": j, "k": k}
                r = table.get((o, j, k))
                if r is None:
                    book.cmp("5", "horizon_neighbours.csv: rows", "row present", True, False, wk)
                    continue
                e, m = longs.get((o, j, k)), main.get((o, j, k))
                sub = "horizon_neighbours.csv: cells"
                book.cmp("5", sub, "set", set_name, r.get("set"), wk)
                book.cmp("5", sub, "rho", ladder[j], cell_float(r.get("rho")), wk)
                book.cmp("5", sub, "status", e[0] if has_result(e) else "missing", r.get("status") or None, wk)
                book.cmp("5", sub, "regular_main_2000",
                         int(m[1][I_MAIN_FIN] == REGULAR) if labelled(m, I_MAIN_FIN) else None,
                         cell_int(r.get(f"regular_main_{n_periods}")), wk)
                for i, h in enumerate(horizons):
                    book.cmp("5", sub, f"regular_{h}", int(e[1][i] == REGULAR) if labelled(e, i) else None,
                             cell_int(r.get(f"regular_{h}")), wk)
                ef = e[3] if has_result(e) else None
                book.cmp("5", sub, "energy_err_final", ef, cell_float(r.get("energy_err_final")), wk)
                book.cmp("5", sub, "energy_miss_final", int(ef > emax) if isinstance(ef, (int, float)) else None,
                         cell_int(r.get("energy_miss_final")), wk)
                b = relong.get((o, j, k)) if k % k_step == 0 and has_result(e) else None
                rechecked = int(has_result(b)) if has_result(e) else None
                book.cmp("5", sub, "rechecked", rechecked, cell_int(r.get("rechecked")), wk)
                book.cmp("5", sub, "regular_final_recheck",
                         int(b[1][final_i] == REGULAR) if labelled(b, final_i) else None,
                         cell_int(r.get("regular_final_recheck")), wk)
    elif planned:
        book.odd("5", "horizon_neighbours.csv does not exist", w)
    for (o, j) in planned:
        for k in range(0, n_per, k_step):
            e, b = longs.get((o, j, k)), relong.get((o, j, k))
            if labelled(e, final_i) and labelled(b, final_i):
                n_re += 1
                if (e[1][final_i] == REGULAR) != (b[1][final_i] == REGULAR):
                    n_re_changed += 1
                    book.note("4", f"long runs: label at {horizons[-1]} periods changes between regular and not "
                                   f"regular in the re-check: {o}, rung {j}, k {k}")
    tot["recheck"], tot["recheck_changed"] = n_re, n_re_changed
    out["recheck_long"] = {"neighbours": n_re, "labels_changed_at_the_final_horizon": n_re_changed,
                           "note": "condition (c) of protocol 10.2 is a sum over horizon_neighbours.csv; "
                                   "the cells rechecked and regular_final_recheck are compared row by row"}
    st = last_stage(stages, "horizon_tables")
    if st:
        info = st.get("info") or {}
        sub = "stage counts: horizon tables"
        book.cmp("5", sub, "orbits", len(in_force), info.get("orbits"), w)
        book.cmp("5", sub, "planned", len(planned_orbits), info.get("planned"), w)
        book.cmp("5", sub, "complete_long", tot["complete_long"], info.get("complete_long"), w)
        book.cmp("5", sub, "long_runs_listed", tot["listed"], info.get("long_runs_listed"), w)
        book.cmp("5", sub, "labels_2000_compared", tot["compared"], info.get("labels_2000_compared"), w)
        book.cmp("5", sub, "labels_2000_differ", tot["differ"], info.get("labels_2000_differ"), w)
        for name in ("horizon_table.csv", "horizon_neighbours.csv", "share_curves_long.csv"):
            if (folder / name).exists():
                book.cmp("6", "tables: checksums of the stage log and of tables_meta.json", f"{name} (stages.jsonl)",
                         sha256_file(folder / name), (info.get("sha256") or {}).get(name), w)
    elif planned:
        book.odd("5", "stages.jsonl: no line of stage horizon_tables", w)
    st = last_stage(stages, "horizon_plan")
    if st:
        info = st.get("info") or {}
        book.cmp("2", "stage counts: horizon plan", "orbits", len(plan_rows), info.get("orbits"), w)
        book.cmp("2", "stage counts: horizon plan", "planned",
                 sum(1 for p in plan_rows.values() if p.get("planned")), info.get("planned"), w)
        book.cmp("2", "stage counts: horizon plan", "long_runs_planned",
                 sum(len(p.get("rungs") or []) for p in plan_rows.values() if p.get("planned")) * n_per,
                 info.get("long_runs_planned"), w)
    return out


# ------------------------------------------------------------------------------------------------
# the run: chain, anchor, manifest, logbook
# ------------------------------------------------------------------------------------------------

def read_manifest(path):
    out = {}
    with open(path) as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line.strip():
                continue
            sha, sep, name = line.partition("  ")
            if sep and len(sha) == 64:
                out[name] = sha
    return out


def chain_of_run(book, run, sets_run, args, test_phase):
    out = {"lines": [], "record_files": {}}
    path = run / "chain.jsonl"
    if not path.exists():
        book.odd("6", "chain.jsonl does not exist")
        return out
    lines = read_jsonl_small(path)
    last = {}
    for i, c in enumerate(lines):
        last[(c.get("set"), c.get("file"))] = i
    for i, c in enumerate(lines):
        s, f, stage = c.get("set"), c.get("file"), c.get("stage")
        where = {"set": s, "stage": stage, "file": f, "line": i + 1}
        row = dict(where, sha256=c.get("sha256"), n_records=c.get("n_records"), ended=c.get("ended"))
        if stage not in JOB_FILES or JOB_FILES[stage][0] != f:
            book.odd("6", "chain.jsonl: a line whose file is not the record file of its stage", where)
        if args.main_only and stage in ("long", "recheck_long"):
            row["state"] = "not opened (--main-only)"
            out["lines"].append(row)
            continue
        if s not in sets_run:
            if args.sets is None:
                book.odd("6", "chain.jsonl: a line of a set that is not run", where)
            row["state"] = "set not in this pass"
            out["lines"].append(row)
            continue
        fp = run / s / f
        if not fp.exists():
            book.cmp("6", "chain: lines against the record files", "record file exists", False, True, where)
            row["state"] = "file missing"
            out["lines"].append(row)
            continue
        key = f"{s}/{f}"
        if key not in out["record_files"]:
            n = 0
            with open(fp, "rb") as fh:
                for raw in fh:
                    n += int(bool(raw.strip()))
            out["record_files"][key] = {"sha256": sha256_file(fp), "lines": n}
        cur = out["record_files"][key]
        if last[(s, f)] != i and (c.get("sha256") != cur["sha256"] or c.get("n_records") != cur["lines"]):
            row["state"] = "superseded by a later line of the same file (choice C15)"
            book.note("6", f"chain.jsonl line {i + 1} ({s}, {stage}) is superseded by a later line of the same file")
            out["lines"].append(row)
            continue
        book.cmp("6", "chain: lines against the record files", "SHA-256 of the record file", cur["sha256"],
                 c.get("sha256"), where)
        book.cmp("6", "chain: lines against the record files", "number of record lines", cur["lines"],
                 c.get("n_records"), where)
        row["state"] = "equal" if cur["sha256"] == c.get("sha256") and cur["lines"] == c.get("n_records") else "DIFFERS"
        if args.logbook_text is not None:
            hit = isinstance(c.get("sha256"), str) and c["sha256"] in args.logbook_text
            book.cmp("6", "logbook: checksums of the chain", "the checksum stands in the logbook", hit, True, where)
            row["in_logbook"] = hit
        out["lines"].append(row)
    # every record file of a set that is run has a line
    for s in sets_run:
        for stage, (f, _) in JOB_FILES.items():
            if args.main_only and stage in ("long", "recheck_long"):
                continue
            if (run / s / f).exists():
                book.cmp("6", "chain: every record file has a line", f"{s}/{f}", (s, f) in last, True,
                         {"set": s, "file": f})
    return out


def write_report(path, run_res, set_results, books, exit_code, args, cfg):
    L = []
    if cfg.get("what_this_is"):
        L.append(str(cfg["what_this_is"]))
        L.append("")
    L.append("# Raw-record pass of the independent recomputation of round 4")
    L.append("")
    L.append(f"Written {now()} by `experiments/141_round4_recompute/raw_pass.py` ({VERSION}, SHA-256 "
             f"`{run_res['script_sha256']}`). An AI agent wrote the script; nobody has reviewed this output.")
    L.append("")
    L.append(f"- Run folder: `{run_res['run_folder']}`; config: `{run_res['config']}` (SHA-256 "
             f"`{run_res['config_sha256']}`, phase `{cfg.get('phase')}`).")
    L.append(f"- Label: the frozen `{LABEL_FILE}` (SHA-256 `{run_res['label_sha256']}`), imported.")
    L.append(f"- Manifest: {('`' + run_res['manifest'] + '`') if run_res.get('manifest') else 'not given'}; "
             f"logbook: {('`' + run_res['logbook'] + '`') if run_res.get('logbook') else 'not given'}.")
    if args.main_only:
        L.append("- Option `--main-only`: no long-run file, horizon plan or horizon table was opened.")
    if args.sets:
        L.append(f"- Option `--sets`: only {', '.join(args.sets)}.")
    L.append(f"- **Exit code: {exit_code}** (0 only if no cell differs, no checksum check fails and nothing is "
             "out of place).")
    L.append("")
    L.append("**No prediction enters.** " + NO_PREDICTION)
    L.append("")
    L.append("## 1. Cells compared and differing, per set and part")
    L.append("")
    L.append("Parts: 1 the label of every record (no table cell; record lines out of place are counted); "
             "2 shares, counts, completeness, ladder, plan; 3 rho_50, codes, flags; 4 the re-check; "
             "5 the long runs at the main horizon and the rows of horizon_neighbours.csv; 6 checksums. "
             "Each cell: compared / differing / out of place.")
    L.append("")
    names = list(set_results.keys())
    L.append("| Part | " + " | ".join(names) + " | run |")
    L.append("|---|" + "---|" * (len(names) + 1))
    for part in ("1", "2", "3", "4", "5", "6"):
        cells = []
        for n in names + ["run"]:
            t = books[n].totals().get(part)
            cells.append("%d / %d / %d" % (t["compared"], t["differing"], t["out_of_place"]) if t else "0 / 0 / 0")
        L.append(f"| {part} | " + " | ".join(cells) + " |")
    cells = []
    for n in names:
        r = set_results[n]
        recs = dict(r.get("records") or {})
        recs.update(((r.get("horizon") or {}).get("records")) or {})
        cells.append(str(sum(c["lines"] for c in recs.values() if c)))
    L.append("| record lines read and labelled (part 1) | " + " | ".join(cells) + " | |")
    L.append("")
    L.append("## 2. Records read and labels formed")
    L.append("")
    L.append("| Set | File | Lines | With a result | Error lines | Reused (marker) | Regular at the last horizon "
             "| Without a label | Word 'fail' | Field linear_error |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    for n, r in set_results.items():
        recs = dict(r.get("records") or {})
        recs.update(((r.get("horizon") or {}).get("records")) or {})
        for f, c in recs.items():
            if not c:
                continue
            lastk = list(c["labels"].keys())[-1]
            labs = c["labels"][lastk]
            nolab = sum(v for k, v in labs.items() if k in NO_LABEL)
            fails = sum(c["labels"][h].get("fail", 0) for h in c["labels"])
            L.append(f"| {n} | {f} | {c['lines']} | {c['records_with_a_result']} | {c['error_lines']} | "
                     f"{c['reused_records']} | {labs.get(REGULAR, 0)} (at {lastk}) | {nolab} | {fails} | "
                     f"{c['records_with_the_field_linear_error']} |")
    L.append("")
    L.append("## 3. Per set")
    for n, r in set_results.items():
        b = books[n]
        L.append("")
        L.append(f"### Set {n}" + (f" (plays {r['plays']})" if r.get("plays") and r["plays"] != n else ""))
        L.append("")
        if r.get("not_run"):
            L.append(f"Not run: {r['not_run'].get('why')}. Files beside `not_run.json`: "
                     f"{r['not_run'].get('other_files_in_the_folder') or 'none'}.")
        elif "orbits" not in r:
            L.append("This set was not read to the end; see the list 'Out of place' below.")
        else:
            c = r.get("complete") or {}
            L.append(f"- Orbits: {r.get('n_orbits')}; ladder: {(r.get('ladder') or {}).get('rungs')} rungs, "
                     f"{(r.get('ladder') or {}).get('n_neighbours_per_rung')} neighbours planned per rung; complete "
                     f"orbits: {c.get('complete')} of {c.get('orbits')}; orbits on which the reading 'label at "
                     f"2,000 periods only' gives another completeness: "
                     f"{len(c.get('orbits_where_the_reading_at_2000_only_differs') or [])}.")
            L.append(f"- Codes of rho_50 at the main horizon (0 inside, -1 below, +1 above the ladder): "
                     f"{r.get('rho50_code_counts_final')}.")
            rc = r.get("recheck") or {}
            L.append(f"- Re-check: {rc.get('planned')} planned, {rc.get('neighbours')} with both labels, "
                     f"{rc.get('labels_changed')} labels that change between regular and not regular (over the "
                     f"complete orbits alone: {rc.get('neighbours_of_complete_orbits')} and "
                     f"{rc.get('labels_changed_of_complete_orbits')}).")
            rs = r.get("rho50_comparison") or {}
            L.append(f"- rho_50 values compared with a table or plan: {rs.get('n')}; not equal to the last digit: "
                     f"{rs.get('not_equal_to_the_last_digit')}; largest relative difference: "
                     f"{rs.get('largest_relative_difference', 0.0):.3g}.")
            h = r.get("horizon")
            if h and h.get("totals"):
                t = h["totals"]
                L.append(f"- Horizon list in force: {h.get('first_n_in_force')} orbits, {h.get('orbits_planned')} "
                         f"planned, {h.get('long_runs_planned')} long runs planned; complete over the long runs: "
                         f"{t['complete_long']}; labels at the main horizon compared: {t['compared']}, differing "
                         f"between regular and not regular: {t['differ']}, differing in the word only: {t['words']}; "
                         f"long re-check: {t['recheck']} with both labels at the final horizon, {t['recheck_changed']} "
                         "that change.")
            elif h:
                L.append(f"- Horizon part: {h}.")
            else:
                L.append("- No horizon list for this set.")
        L.append("")
        L.append("| Part | Sub-part | Compared | Differing |")
        L.append("|---|---|---|---|")
        for part, subs in sorted(b.parts.items()):
            for sub, s in subs.items():
                L.append(f"| {part} | {sub} | {s['compared']} | {s['differing']} |")
        L.append("")
        write_lists(L, b)
    L.append("")
    L.append("## 4. The run: chain, anchor, manifest, logbook")
    L.append("")
    b = books["run"]
    L.append("| Part | Sub-part | Compared | Differing |")
    L.append("|---|---|---|---|")
    for part, subs in sorted(b.parts.items()):
        for sub, s in subs.items():
            L.append(f"| {part} | {sub} | {s['compared']} | {s['differing']} |")
    L.append("")
    L.append("| Line | Set | Stage | File | Records | SHA-256 in chain.jsonl | Against the file | In the logbook |")
    L.append("|---|---|---|---|---|---|---|---|")
    for c in (run_res.get("chain") or {}).get("lines", []):
        L.append(f"| {c.get('line')} | {c.get('set')} | {c.get('stage')} | {c.get('file')} | {c.get('n_records')} | "
                 f"`{c.get('sha256')}` | {c.get('state')} | "
                 f"{ {True: 'yes', False: 'NO', None: 'not asked'}[c.get('in_logbook')] } |")
    L.append("")
    a = run_res.get("anchor") or {}
    L.append(f"- `seals_anchor.json`: SHA-256 `{short(a.get('sha256'))}`; `config_sha256` in it "
             f"`{a.get('config_sha256')}`; `manifest_sha256` in it `{short(a.get('manifest_sha256'))}`; sets not "
             f"run: {a.get('sets_not_run')}.")
    L.append("")
    write_lists(L, b)
    L.append("")
    L.append("## 5. What the texts did not determine, and what this pass took")
    L.append("")
    for code, title, text in CHOICES:
        L.append(f"- **{code}, {title}.** {text}")
    L.append("")
    L.append("## 6. Changes after version 1 was fixed, and differences that are known in advance")
    L.append("")
    L.append("Version 1 was fixed by checksum before `r4_tables.py` was opened. Changes of version 2:")
    L.append("")
    for code, title, text in CHANGES_AFTER_V1:
        L.append(f"- **Change {code}, {title}.** {text}")
    L.append("")
    L.append("Places where the pipeline and this pass can give different numbers (read in `r4_tables.py` after "
             "version 1 was fixed; kept, not removed). None arises unless a record with a result has no label; "
             "section 2 prints that number per file:")
    L.append("")
    for t in KNOWN_IN_ADVANCE:
        L.append(f"- {t}")
    L.append("")
    L.append("## 7. Not checked by this pass")
    L.append("")
    for t in NOT_CHECKED:
        L.append(f"- {t}")
    L.append("")
    with open(path, "w") as fh:
        fh.write("\n".join(L))


#: sub-parts whose values are the checksum of a seal, an anchor or a manifest. In the Markdown
#: report such a checksum is given by its first 12 digits (LOGBOOK.md entry 33, decision 16:
#: the 64 digits stand in the registering lines of the logbook only); the JSON files of this
#: pass, like the files of the pipeline, hold them in full.
SHORT_IN_REPORT = ("anchor", "seal: the seal", "tables_meta.json: seal and anchor", "cost file", "logbook: registering")


def short(sha):
    return f"{sha[:12]} (first 12 digits)" if isinstance(sha, str) and len(sha) == 64 else sha


def write_lists(L, b, cap=400):
    if b.differences:
        L.append(f"**Differences ({len(b.differences)}):**")
        L.append("")
        for d in b.differences[:cap]:
            mine, theirs = d["this_pass"], d["pipeline"]
            if d["sub"].startswith(SHORT_IN_REPORT):
                mine, theirs = short(mine), short(theirs)
            L.append(f"- part {d['part']}, {d['sub']}: {d['what']}; where: {json.dumps(d['where'])}; this pass: "
                     f"`{json.dumps(mine)}`; pipeline: `{json.dumps(theirs)}`")
        if len(b.differences) > cap:
            L.append(f"- and {len(b.differences) - cap} more, every one of them in the JSON file.")
    else:
        L.append("Differences: none.")
    L.append("")
    if b.out_of_place:
        L.append(f"**Out of place ({len(b.out_of_place)}):**")
        L.append("")
        for o in b.out_of_place[:cap]:
            L.append(f"- part {o['part']}: {o['what']}; where: {json.dumps(o['where'])}")
        if len(b.out_of_place) > cap:
            L.append(f"- and {len(b.out_of_place) - cap} more, every one of them in the JSON file.")
    else:
        L.append("Out of place: nothing.")
    L.append("")
    if b.notes:
        L.append(f"Notes ({len(b.notes)}):")
        L.append("")
        for o in b.notes[:cap]:
            L.append(f"- part {o['part']}: {o['text']}")
        if len(b.notes) > cap:
            L.append(f"- and {len(b.notes) - cap} more in the JSON file.")
        L.append("")


def book_json(b):
    return {"cells": b.parts, "totals_per_part": b.totals(), "differences": b.differences,
            "out_of_place": b.out_of_place, "notes": b.notes}


def main(argv=None):
    ap = argparse.ArgumentParser(description="raw-record pass of the independent recomputation of round 4")
    ap.add_argument("--run-folder", required=True)
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--manifest")
    ap.add_argument("--logbook")
    ap.add_argument("--sets", help="comma-separated; default: every set of order_of_sets")
    ap.add_argument("--main-only", action="store_true",
                    help="do not open the long-run files, the horizon plan or the horizon tables")
    args = ap.parse_args(argv)

    if os.environ.get("RFI_UNSEAL_LOCKBOX"):
        print("refused: RFI_UNSEAL_LOCKBOX is set")
        return 2
    run = Path(args.run_folder).resolve()
    out = Path(args.out).resolve()
    if not run.is_dir():
        print(f"refused: the run folder {run} does not exist")
        return 2
    if inside(out, run) or inside(run, out):
        print("refused: the output folder lies inside the run folder, or the run folder inside it")
        return 2
    if inside(out, ROOT / BLIND_ROOT):
        print(f"refused: nothing is written under {BLIND_ROOT}/")
        return 2
    if "sealed" in run.parts:
        print("refused: a sealed folder")
        return 2
    cfg_path = Path(args.config).resolve()
    cfg = read_json(cfg_path)
    cfg_sha = sha256_file(cfg_path)
    test_phase = cfg.get("phase") == "test"
    args.sets = [s for s in args.sets.split(",") if s] if args.sets else None
    manifest = read_manifest(args.manifest) if args.manifest else None
    args.logbook_text = Path(args.logbook).read_text() if args.logbook else None

    print(f"{VERSION}; {now()}")
    print(f"run folder {rel(run)}; config {rel(cfg_path)} (phase {cfg.get('phase')}); out {rel(out)}")
    print("No prediction enters this pass: no predicted radius is parsed, and nothing is compared with one.")

    run_book = Book()
    LV2, label_sha = load_label(run_book, cfg, manifest)
    run_res = {"what_this_is": "raw-record pass of the independent recomputation (PROTOCOL_ROUND4.md 13.5): the run",
               "version": VERSION, "written": now(), "script_sha256": sha256_file(Path(__file__).resolve()),
               "run_folder": rel(run), "config": rel(cfg_path), "config_sha256": cfg_sha, "phase": cfg.get("phase"),
               "label_sha256": label_sha, "manifest": rel(args.manifest) if args.manifest else None,
               "logbook": rel(args.logbook) if args.logbook else None, "main_only": bool(args.main_only),
               "no_prediction": NO_PREDICTION, "command": " ".join(sys.argv)}
    if cfg.get("what_this_is"):
        run_res["rehearsal"] = cfg["what_this_is"]
    want_root = cfg.get("out_root")
    if want_root:
        run_book.cmp("6", "config", "the run folder is the out_root of the config", rel(run), want_root)

    # anchor
    anchor_path = run / "seals_anchor.json"
    anchor = {}
    args.anchor_sha = None
    if anchor_path.exists():
        anchor = read_json(anchor_path)
        args.anchor_sha = sha256_file(anchor_path)
        run_res["anchor"] = {"sha256": args.anchor_sha, "config_sha256": anchor.get("config_sha256"),
                             "manifest_sha256": anchor.get("manifest_sha256"),
                             "sets_not_run": anchor.get("sets_not_run"), "written": anchor.get("written")}
        run_book.cmp("6", "anchor: config", "config_sha256 of the anchor against the config given", cfg_sha,
                     anchor.get("config_sha256"))
        if manifest is not None:
            run_book.cmp("6", "anchor: manifest", "manifest_sha256 of the anchor against the manifest file",
                         sha256_file(args.manifest), anchor.get("manifest_sha256"))
            run_book.cmp("6", "anchor: manifest", "config_sha256 of the anchor against the line of the config "
                         "on the manifest", manifest.get(rel(cfg_path)), anchor.get("config_sha256"))
        if args.logbook_text is not None:
            run_book.cmp("6", "logbook: registering lines", "line 'ROUND4 ANCHOR SHA-256: <anchor>' in the logbook",
                         f"ROUND4 ANCHOR SHA-256: {args.anchor_sha}" in args.logbook_text, True)
            if manifest is not None:
                run_book.cmp("6", "logbook: registering lines",
                             "line 'ROUND4 FREEZE MANIFEST SHA-256: <manifest>' in the logbook",
                             f"ROUND4 FREEZE MANIFEST SHA-256: {sha256_file(args.manifest)}" in args.logbook_text,
                             True)
    else:
        run_book.odd("6", "seals_anchor.json does not exist")
    cost = None
    if (run / "cost_after_main.json").exists():
        cost = read_json(run / "cost_after_main.json")
        run_res["cost_after_main_sha256"] = sha256_file(run / "cost_after_main.json")
        run_book.cmp("6", "cost file", "anchor_sha256 of cost_after_main.json", args.anchor_sha,
                     cost.get("anchor_sha256"))
        if args.logbook_text is not None:
            run_book.cmp("6", "logbook: plan and cost files", "SHA-256 of cost_after_main.json in the logbook",
                         run_res["cost_after_main_sha256"] in args.logbook_text, True)
    else:
        run_book.note("6", "cost_after_main.json does not exist; horizon_first_n is taken from the config")

    proto = ROOT / PROTOCOL_FILE
    proto_ladders = protocol_ladders(proto) if proto.exists() else {}

    order = list(cfg.get("order_of_sets") or cfg["sets"].keys())
    todo = [s for s in order if args.sets is None or s in args.sets]
    if args.sets:
        for s in args.sets:
            if s not in order:
                print(f"refused: {s} is not a set of the config")
                return 2
    set_results, books = {}, {}
    for s in todo:
        t0 = time.time()
        try:
            res, book = do_set(LV2, s, run, cfg, manifest, args, anchor, cost, proto_ladders, test_phase)
        except Exception as exc:  # the report is still written; the exit code is 1
            import traceback
            res, book = {"set": s, "plays": cfg["sets"].get(s, {}).get("plays", s), "version": VERSION}, Book()
            book.odd("1", f"the pass stopped on this set with {type(exc).__name__}: {exc}; nothing of the set "
                          "counts as checked", {"set": s, "traceback": traceback.format_exc()[-1500:]})
            print(f"set {s}: THE PASS STOPPED: {type(exc).__name__}: {exc}")
        res["written"] = now()
        res.update(book_json(book))
        res["choices"] = [{"code": c, "what": t, "taken": x} for c, t, x in CHOICES]
        res["exit_code_of_this_set"] = 0 if book.clean() else 1
        set_results[s], books[s] = res, book
        tot = book.totals()
        print(f"set {s}: " + ("not run; " if res.get("not_run") else "") + "; ".join(
            f"part {p}: {t['compared']} compared, {t['differing']} differing, {t['out_of_place']} out of place"
            for p, t in tot.items()) + f"  [{time.time() - t0:.1f} s]")
    sets_run = [s for s in todo if not set_results[s].get("not_run") and (run / s).is_dir()]
    run_res["sets"] = {s: ("not run" if set_results[s].get("not_run") else "run") for s in todo}
    for s in anchor.get("sets_not_run") or {}:
        if s in set_results and not set_results[s].get("not_run"):
            run_book.odd("6", "the anchor lists a set as not run that has files", {"set": s})
    try:
        run_res["chain"] = chain_of_run(run_book, run, sets_run, args, test_phase)
    except Exception as exc:
        run_res["chain"] = {"lines": []}
        run_book.odd("6", f"the check of chain.jsonl stopped with {type(exc).__name__}: {exc}")
    books["run"] = run_book
    tot = run_book.totals()
    print("run: " + "; ".join(
        f"part {p}: {t['compared']} compared, {t['differing']} differing, {t['out_of_place']} out of place"
        for p, t in tot.items()))
    exit_code = 0 if all(b.clean() for b in books.values()) else 1
    run_res.update(book_json(run_book))
    run_res["exit_code"] = exit_code
    run_res["not_checked"] = NOT_CHECKED
    run_res["changes_after_version_1"] = [{"change": c, "what": t, "text": x} for c, t, x in CHANGES_AFTER_V1]
    run_res["differences_known_in_advance"] = KNOWN_IN_ADVANCE

    out.mkdir(parents=True, exist_ok=True)
    for s, res in set_results.items():
        with open(out / f"raw_pass_{s}.json", "w") as fh:
            json.dump(res, fh, indent=1)
            fh.write("\n")
    with open(out / "raw_pass_run.json", "w") as fh:
        json.dump(run_res, fh, indent=1)
        fh.write("\n")
    write_report(out / "RAW_PASS_REPORT.md", run_res, set_results, books, exit_code, args, cfg)
    n_diff = sum(len(b.differences) for b in books.values())
    n_odd = sum(len(b.out_of_place) for b in books.values())
    print(f"differences: {n_diff}; out of place: {n_odd}; exit code {exit_code}")
    print(f"written: {rel(out)}/RAW_PASS_REPORT.md, raw_pass_run.json, " +
          ", ".join(f"raw_pass_{s}.json" for s in set_results))
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
