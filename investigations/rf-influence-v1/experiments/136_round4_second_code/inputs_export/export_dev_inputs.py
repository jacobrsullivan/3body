"""Round 4, second code: export of the inputs of the prediction, so that the author of an
independent second code never has to open the library or the loader.

Written 27 December 2026 by an AI research agent (label "inputs-export"). Not reviewed by a
mathematician or a statistician. Nothing here is a test result.

DEVELOPMENT DATA ONLY. The 855 in-scope development orbits of rounds 1 to 3 come from the loader
that the library's own run used (experiments/132_round4_rule/r4_dev.py, imported read-only); the
24 stand-in rows are a byte copy of results/132_round4_rule/standin_prep.jsonl. No orbit of a
round-4 test family is read. No neighbour is integrated; this script integrates nothing at all
and does not import the library r4_rule.py. No sealed file is opened; RFI_UNSEAL_LOCKBOX is
never set. No git command.

What is written, to results/136_round4_second_code/inputs/:
    dev_prep.jsonl       one line per development orbit, in the order of
                         results/132_round4_rule/dev_per_orbit.csv. Each line is a JSON object
                         with exactly these entries (RULE_TEXT_ROUND4.md, section 2.1):
                             id      "<set>#<row>", the key of dev_per_orbit.csv
                             orb     masses, state0, period, relative_rotation, ell, u
                             twist   status, omega, sigma, tau, action_unit
                             K       whole number
                             m       [m_1, m_2], whole numbers
                         Numbers are written by json.dumps (shortest text that reads back to the
                         same double).
    standin_prep.jsonl   byte copy.
The README of that folder is written by hand from the facts this script prints
(inputs_facts.json in this folder holds them; it holds no number of the library).

Of dev_per_orbit.csv this script reads four columns and no other: key, K, m_1, m_2 (the key and
the echo of the inputs K and m). It reads no radius, level or excursion.

Run:  cd experiments/136_round4_second_code/inputs_export
      PYTHONDONTWRITEBYTECODE=1 ../../../.env/bin/python -B export_dev_inputs.py
"""
from __future__ import annotations

import collections
import csv
import hashlib
import json
import math
import os
import pathlib
import shutil
import sys

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set.")

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LIB = ROOT / "experiments" / "132_round4_rule"
SRC = ROOT / "results" / "132_round4_rule"
OUT = ROOT / "results" / "136_round4_second_code" / "inputs"
sys.path.insert(0, str(LIB))

import r4_dev as D  # noqa: E402  (the loader of the library's run; read-only)

ORB_ENTRIES = ("masses", "state0", "period", "relative_rotation", "ell", "u")
TWIST_ENTRIES = ("status", "omega", "sigma", "tau", "action_unit")
TOP = ("id", "orb", "twist", "K", "m")


def sha256(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def key_paths(obj, prefix=""):
    """Every key of a JSON object, nested dicts included, as dotted paths."""
    out = []
    for k, v in obj.items():
        out.append(prefix + k)
        if isinstance(v, dict):
            out += key_paths(v, prefix + k + ".")
    return out


def is_float(x):
    return isinstance(x, float) and math.isfinite(x)


def is_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def build_row(rec):
    """The exported row of one loader record. Raises when an entry has an unexpected type."""
    o, t = rec["orb"], rec["twist"]
    orb = {k: o[k] for k in ORB_ENTRIES}
    assert len(orb["masses"]) == 3 and all(is_float(x) for x in orb["masses"]), rec["key"]
    assert len(orb["state0"]) == 12 and all(is_float(x) for x in orb["state0"]), rec["key"]
    for k in ("period", "relative_rotation", "ell", "u"):
        assert is_float(orb[k]), (rec["key"], k, orb[k])
    twist = {"status": t["_status"], "omega": t["omega"], "sigma": t["sigma"], "tau": t["tau"], "action_unit": t["action_unit"]}
    assert twist["status"] == "ok", (rec["key"], twist["status"])
    assert len(twist["omega"]) == 2 and all(is_float(x) for x in twist["omega"]), rec["key"]
    assert len(twist["sigma"]) == 2 and all(is_int(x) and x in (-1, 1) for x in twist["sigma"]), rec["key"]
    assert len(twist["tau"]) == 2 and all(len(r) == 2 and all(is_float(x) for x in r) for r in twist["tau"]), rec["key"]
    assert is_float(twist["action_unit"]), rec["key"]
    K, m = rec["K"], [int(rec["m"][0]), int(rec["m"][1])]
    assert is_int(K) and K >= 1 and tuple(m) == tuple(rec["m"]), rec["key"]
    return {"id": rec["key"], "orb": orb, "twist": twist, "K": K, "m": m}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    # the loader drops twist.status; carry it and the raw sigma through without changing the loader
    raw_twist = D._twist

    def twist_with_status(tw):
        d = raw_twist(tw)
        assert all(float(x) == int(x) for x in tw["sigma"])
        assert [float(x) for x in tw["omega"]] == list(tw["omega"]), "omega is not stored as doubles"
        d["_status"] = tw.get("status")
        d["_n_source_entries"] = len(tw)
        return d

    D._twist = twist_with_status
    recs = D.all_records()
    rows = [build_row(r) for r in recs]

    # order, K and m against the library's table (four columns read, no other)
    with (SRC / "dev_per_orbit.csv").open(newline="") as fh:
        table = [(r["key"], int(r["K"]), int(r["m_1"]), int(r["m_2"])) for r in csv.DictReader(fh)]
    assert len(rows) == len(table) == 855, (len(rows), len(table))
    assert [r["id"] for r in rows] == [t[0] for t in table], "order differs from dev_per_orbit.csv"
    assert [(r["K"], r["m"][0], r["m"][1]) for r in rows] == [t[1:] for t in table], "K or m differs from dev_per_orbit.csv"
    assert len({r["id"] for r in rows}) == 855

    with (OUT / "dev_prep.jsonl").open("w") as fh:
        for r in rows:
            fh.write(json.dumps(r, allow_nan=False) + "\n")
    shutil.copyfile(SRC / "standin_prep.jsonl", OUT / "standin_prep.jsonl")
    assert (OUT / "standin_prep.jsonl").read_bytes() == (SRC / "standin_prep.jsonl").read_bytes()

    # read back: every number equal as a double to the loader's record
    back = [json.loads(line) for line in (OUT / "dev_prep.jsonl").read_text().splitlines()]
    assert back == rows
    for b, rec in zip(back, recs):
        assert b["orb"] == {k: rec["orb"][k] for k in ORB_ENTRIES}
        assert all(b["twist"][k] == rec["twist"][k] for k in ("omega", "sigma", "tau", "action_unit"))
        assert b["K"] == rec["K"] and tuple(b["m"]) == tuple(rec["m"])
    stand = [json.loads(line) for line in (OUT / "standin_prep.jsonl").read_text().splitlines() if line.strip()]

    # the keys of every line, both files
    listing = {}
    for name, lines in (("dev_prep.jsonl", back), ("standin_prep.jsonl", stand)):
        c = collections.Counter()
        shapes = collections.Counter()
        for ln in lines:
            kp = key_paths(ln)
            c.update(kp)
            shapes[tuple(kp)] += 1
        listing[name] = {"lines": len(lines), "distinct_key_layouts": len(shapes), "key_paths_with_line_counts": dict(c)}
    assert set(listing["dev_prep.jsonl"]["key_paths_with_line_counts"]) == set(TOP) | {"orb." + k for k in ORB_ENTRIES} | {"twist." + k for k in TWIST_ENTRIES}
    assert all(v == 855 for v in listing["dev_prep.jsonl"]["key_paths_with_line_counts"].values())

    # key names against the column names of the library's two output tables
    def header(p):
        with p.open(newline="") as fh:
            return next(csv.reader(fh))
    out_cols = set(header(SRC / "dev_per_orbit.csv")) | set(header(SRC / "standin_per_orbit.csv"))
    shared = {}
    for name in listing:
        leaf = {kp.split(".")[-1] for kp in listing[name]["key_paths_with_line_counts"]}
        shared[name] = sorted(leaf & out_cols)

    # facts about the rows (inputs only)
    per_set = collections.Counter(r["id"].split("#")[0] for r in rows)
    kdist = collections.Counter(r["K"] for r in rows)
    k_by_set = {s: dict(sorted(collections.Counter(r["K"] for r in rows if r["id"].split("#")[0] == s).items())) for s in per_set}
    m_by_K = {str(K): dict(collections.Counter("%d,%d" % tuple(r["m"]) for r in rows if r["K"] == K)) for K in sorted(kdist)}
    om = [r["twist"]["omega"] for r in rows]
    com_q, com_v, asym, msum = [], [], [], []
    for r in rows:
        mm, x = r["orb"]["masses"], r["orb"]["state0"]
        M = sum(mm)
        msum.append(M)
        com_q.append(max(abs(sum(mm[b] * x[2 * b + c] for b in range(3))) / M / r["orb"]["ell"] for c in (0, 1)))
        com_v.append(max(abs(sum(mm[b] * x[6 + 2 * b + c] for b in range(3))) / M / r["orb"]["u"] for c in (0, 1)))
        t = r["twist"]["tau"]
        asym.append(abs(t[0][1] - t[1][0]) / max(abs(t[0][1]), abs(t[1][0]), 1e-300))
    seen = collections.Counter(json.dumps([r["orb"]["masses"], r["orb"]["state0"], r["orb"]["period"]]) for r in rows)
    facts = {
        "dev_prep.jsonl": {"lines": len(rows), "sha256": sha256(OUT / "dev_prep.jsonl"), "bytes": (OUT / "dev_prep.jsonl").stat().st_size},
        "standin_prep.jsonl": {"lines": len(stand), "sha256": sha256(OUT / "standin_prep.jsonl"), "bytes": (OUT / "standin_prep.jsonl").stat().st_size,
                               "sha256_of_source": sha256(SRC / "standin_prep.jsonl")},
        "sources": {p: sha256(ROOT / p) for p in ("experiments/132_round4_rule/r4_dev.py", "experiments/132_round4_rule/RULE_TEXT_ROUND4.md",
                                                  "results/132_round4_rule/dev_per_orbit.csv")},
        "orbits_per_set": dict(per_set),
        "key_listing": listing,
        "key_names_shared_with_a_column_of_the_library_tables": shared,
        "K_counts": dict(sorted(kdist.items())), "K_counts_per_set": k_by_set, "m_counts_per_K": m_by_K,
        "omega": {"min_omega_1": min(o[0] for o in om), "max_omega_2": max(o[1] for o in om),
                  "rows_with_omega_1_above_omega_2": sum(o[0] > o[1] for o in om),
                  "rows_with_an_omega_outside_0_to_half": sum(not (0 < o[0] < 0.5 and 0 < o[1] < 0.5) for o in om)},
        "sigma_counts": dict(collections.Counter("%d,%d" % tuple(r["twist"]["sigma"]) for r in rows)),
        "relative_rotation": {"rows_equal_to_0": sum(r["orb"]["relative_rotation"] == 0.0 for r in rows),
                              "min": min(r["orb"]["relative_rotation"] for r in rows), "max": max(r["orb"]["relative_rotation"] for r in rows)},
        "period": {"min": min(r["orb"]["period"] for r in rows), "max": max(r["orb"]["period"] for r in rows)},
        "total_mass": {"min": min(msum), "max": max(msum)},
        "smallest_mass": min(min(r["orb"]["masses"]) for r in rows),
        "centre_of_mass_largest_scaled_offset": {"position_over_ell": max(com_q), "velocity_over_u": max(com_v)},
        "tau_largest_relative_asymmetry": max(asym),
        "rows_with_tau_12_not_bit_equal_to_tau_21": sum(r["twist"]["tau"][0][1] != r["twist"]["tau"][1][0] for r in rows),
        "orbits_stored_twice_same_masses_state_period": sum(v > 1 for v in seen.values()),
        "source_twist_entries_per_row_counts": dict(collections.Counter(rec["twist"]["_n_source_entries"] for rec in recs)),
    }
    (HERE / "inputs_facts.json").write_text(json.dumps(facts, indent=1) + "\n")
    show = dict(facts)
    print(json.dumps(show, indent=1))


if __name__ == "__main__":
    main()
