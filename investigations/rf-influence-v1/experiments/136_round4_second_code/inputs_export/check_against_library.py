"""Round 4, second code, inputs export: the exported rows give the library's stored numbers.

Written 27 December 2026 by an AI research agent (label "inputs-export"). DEVELOPMENT DATA ONLY.
No neighbour is integrated (the library integrates the reference orbit and its first-order
variational equations, nothing else). No orbit of a round-4 test family is read. No sealed file.

For a sample of rows of results/136_round4_second_code/inputs/dev_prep.jsonl (two per set by
default: the rows at one third and at two thirds of the set), the row as parsed from the file is
handed to the library, `predict(row["orb"], row["twist"], row["K"], row["m"])`, and every key of
the result except the CPU times and the version string is compared with the row of the same key
of results/132_round4_rule/dev_per_orbit.csv.

The library is read ONCE as bytes, its SHA-256 is recorded, and those bytes are what every
process runs (the file was being changed by another task on the day of writing).

THIS FILE'S OUTPUT STAYS OUT OF THE INPUTS FOLDER. It writes library_check.json beside itself,
with relative differences and counts only: no radius, level or excursion is written.

Run:  cd experiments/136_round4_second_code/inputs_export
      PYTHONDONTWRITEBYTECODE=1 ../../../.env/bin/python -B check_against_library.py --workers 2
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import multiprocessing as mp
import os
import pathlib
import sys
import types

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set.")

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LIB_PATH = ROOT / "experiments" / "132_round4_rule" / "r4_rule.py"
INPUTS = ROOT / "results" / "136_round4_second_code" / "inputs" / "dev_prep.jsonl"
TABLE = ROOT / "results" / "132_round4_rule" / "dev_per_orbit.csv"
SKIP = ("cpu_phase_data", "cpu_projector_and_hull", "cpu_cloud", "cpu_cloud2", "cpu_total", "library")

_LIB = None


def _init(source):
    global _LIB
    mod = types.ModuleType("r4_rule_bytes")
    mod.__file__ = str(LIB_PATH)          # the library finds the campaign folder from its own path
    sys.modules["r4_rule_bytes"] = mod
    exec(compile(source, str(LIB_PATH), "exec"), mod.__dict__)
    _LIB = mod


def _same(new, old_text):
    """(equal as written, relative difference or None). `old_text` is the cell of the CSV."""
    if new is None or (isinstance(new, float) and math.isnan(new)):
        return old_text in ("", "nan", "NaN"), None
    if isinstance(new, str):
        return new == old_text, None
    if isinstance(new, (bool, int)) and not isinstance(new, float):
        try:
            return float(old_text) == float(new), None
        except ValueError:
            return False, None
    new = float(new)
    try:
        old = float(old_text)
    except ValueError:
        return False, None
    if new == old:
        return True, 0.0
    if math.isinf(new) or math.isinf(old) or old == 0.0:
        return False, math.inf
    return False, abs(new / old - 1.0)


def work(job):
    row, stored = job
    out = {"id": row["id"]}
    try:
        o = _LIB.predict(row["orb"], row["twist"], row["K"], row["m"])
    except Exception as exc:  # noqa: BLE001
        out.update({"run": "error", "error": repr(exc)[:300]})
        return out
    keys = [k for k in _LIB.KEYS if k not in SKIP]
    differ, worst, n_float = [], 0.0, 0
    for k in keys:
        eq, rel = _same(o[k], stored[k])
        if rel is not None:
            n_float += 1
            worst = max(worst, rel)
        if not eq:
            differ.append({"key": k, "relative_difference": rel})
    out.update({"run": "ok", "status_of_the_prediction": o["status"], "keys_compared": len(keys), "keys_that_are_numbers_with_a_fraction": n_float,
                "keys_not_equal_as_written": differ, "largest_relative_difference": worst})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--per-set", type=int, default=2)
    a = ap.parse_args()
    assert 1 <= a.workers <= 2
    source = LIB_PATH.read_bytes()
    lib_sha = hashlib.sha256(source).hexdigest()
    rows = [json.loads(line) for line in INPUTS.read_text().splitlines()]
    with TABLE.open(newline="") as fh:
        table = {r["key"]: r for r in csv.DictReader(fh)}
    by_set = {}
    for r in rows:
        by_set.setdefault(r["id"].split("#")[0], []).append(r)
    chosen = []
    for s, lst in by_set.items():
        n = len(lst)
        idx = sorted({(j * n) // (a.per_set + 1) for j in range(1, a.per_set + 1)})
        chosen += [lst[i] for i in idx]
    jobs = [(r, table[r["id"]]) for r in chosen]
    with mp.get_context("spawn").Pool(a.workers, initializer=_init, initargs=(source,)) as pool:
        res = pool.map(work, jobs, chunksize=1)
    ok = [r for r in res if r["run"] == "ok"]
    summary = {
        "what": "rows of dev_prep.jsonl handed to the library's predict, against dev_per_orbit.csv; relative differences and counts only",
        "library_sha256_of_the_bytes_run": lib_sha,
        "library_sha256_after_the_run": hashlib.sha256(LIB_PATH.read_bytes()).hexdigest(),
        "inputs_sha256": hashlib.sha256(INPUTS.read_bytes()).hexdigest(),
        "table_sha256": hashlib.sha256(TABLE.read_bytes()).hexdigest(),
        "orbits_run": len(res), "orbits_per_set": {s: sum(r["id"].split("#")[0] == s for r in res) for s in by_set},
        "orbits_with_an_error": len(res) - len(ok),
        "orbits_with_every_key_equal_as_written": sum(not r["keys_not_equal_as_written"] for r in ok),
        "largest_relative_difference_over_all_orbits_and_keys": max((r["largest_relative_difference"] for r in ok), default=None),
        "keys_compared_per_orbit": sorted({r["keys_compared"] for r in ok}),
        "per_orbit": res,
    }
    (HERE / "library_check.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "per_orbit"}, indent=1))
    for r in res:
        print(r["id"], r["run"], r.get("status_of_the_prediction"), "keys not equal:", [d["key"] for d in r.get("keys_not_equal_as_written", [])],
              "largest rel:", r.get("largest_relative_difference"), r.get("error", ""))


if __name__ == "__main__":
    main()
