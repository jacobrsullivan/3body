"""Round 4, second code, inputs export: no output of the library is in the two input files.

Written 27 December 2026 by an AI research agent (label "inputs-export"). DEVELOPMENT DATA ONLY
(the 855 development orbits and the 24 stand-ins of experiment 132). Nothing is integrated; the
library is not imported.

Two checks, for results/136_round4_second_code/inputs/dev_prep.jsonl and standin_prep.jsonl:
  1. Keys. Every key of every line (nested ones as dotted paths) is listed with the number of
     lines that hold it, and the last part of each key is compared with the column names of the
     library's output tables (results/132_round4_rule/dev_per_orbit.csv, standin_per_orbit.csv).
  2. Values. For every line, every number of the line that is not a whole number is looked for,
     as a double, among the cells of the library's table row of the same orbit. A number found
     there is reported with the column it was found in. Columns that echo an input (declared in
     ECHO below) are the only ones in which a match is expected.
It writes no_output_check.json beside itself: key names, column names and counts; no radius,
level or excursion is written.

Run:  PYTHONDONTWRITEBYTECODE=1 ../../../.env/bin/python -B check_no_library_output.py
"""
from __future__ import annotations

import collections
import csv
import json
import math
import os
import pathlib
import sys

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
INP = ROOT / "results" / "136_round4_second_code" / "inputs"
SRC = ROOT / "results" / "132_round4_rule"
#: columns of the library's tables that repeat an input or a parameter of the orbit (not an output)
ECHO = {"key", "id", "set", "family", "row", "K", "m_1", "m_2", "class", "draw", "m2", "m3", "e", "beta", "q", "in_scope",
        "period", "omega_1", "omega_2", "n_dir", "seed", "second_seed"}


def key_paths(obj, prefix=""):
    out = []
    for k, v in obj.items():
        out.append(prefix + k)
        if isinstance(v, dict):
            out += key_paths(v, prefix + k + ".")
    return out


def numbers(obj, path=""):
    """(path, value) of every number with a fractional part in a JSON value."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from numbers(v, path + "." + k if path else k)
    elif isinstance(obj, list):
        for v in obj:
            yield from numbers(v, path)
    elif isinstance(obj, float) and math.isfinite(obj) and obj != int(obj):
        yield path, obj


def one(file_name, table_name, id_col):
    lines = [json.loads(s) for s in (INP / file_name).read_text().splitlines() if s.strip()]
    with (SRC / table_name).open(newline="") as fh:
        rd = csv.DictReader(fh)
        cols = list(rd.fieldnames)
        table = {r[id_col]: r for r in rd}
    counts = collections.Counter()
    for ln in lines:
        counts.update(key_paths(ln))
    leaf = {k.split(".")[-1] for k in counts}
    found = collections.Counter()
    n_numbers = 0
    for ln in lines:
        trow = table[ln["id"]]
        cells = collections.defaultdict(list)
        for c, text in trow.items():
            try:
                v = float(text)
            except (TypeError, ValueError):
                continue
            if math.isfinite(v) and v != int(v):
                cells[v].append(c)
        for path, v in numbers(ln):
            n_numbers += 1
            for c in cells.get(v, ()):
                found[(path, c)] += 1
    matches = [{"entry_of_the_line": p, "column_of_the_table": c, "lines": n, "column_is_an_echo_of_an_input": c in ECHO}
               for (p, c), n in sorted(found.items())]
    return {"file": file_name, "lines": len(lines), "table": table_name, "lines_with_a_table_row": sum(ln["id"] in table for ln in lines),
            "key_paths_with_line_counts": dict(counts),
            "key_names_equal_to_a_column_name": sorted(leaf & set(cols)),
            "key_names_equal_to_a_column_that_is_not_an_echo": sorted((leaf & set(cols)) - ECHO),
            "numbers_with_a_fraction_looked_up": n_numbers,
            "matches_of_values": matches,
            "matches_in_a_column_that_is_not_an_echo": sum(m["lines"] for m in matches if not m["column_is_an_echo_of_an_input"])}


def main():
    res = [one("dev_prep.jsonl", "dev_per_orbit.csv", "key"), one("standin_prep.jsonl", "standin_per_orbit.csv", "id")]
    (HERE / "no_output_check.json").write_text(json.dumps(res, indent=1) + "\n")
    for r in res:
        print(json.dumps({k: v for k, v in r.items() if k != "key_paths_with_line_counts"}, indent=1))


if __name__ == "__main__":
    main()
