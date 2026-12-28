"""DEVELOPMENT PHASE (26 December 2026, before the round-3 freeze). Nothing here is a test result.

Compares the output folders of the trial "test-phase" run (development sets under the names
A, D, C2, L, H, U, in a scratch mirror) with the rehearsal on record
(results/110_round3_test/rehearsal_dev_v3/, 3 worker processes, phase "development_rehearsal").

    python -B compare_with_rehearsal.py <trial out_root> <rehearsal out_root> [--sets L,H] [--json out.json]

What "equal" means here
    jsonl files   records are matched by their id; two records are equal when every field is equal
                  after fields that hold a run time are removed (any key that begins with "cpu" or
                  "wall", the keys "seconds" and "cpu_per_period", any key that ends in "_seconds").
    predictions.csv   equal cell by cell as text, the column "set" left out (the set carries
                  another name in the trial).
    selection.json, second_plan.json, analysis json   equal key by key; the keys that must differ
                  by construction (set name, phase, banner, paths, checksums that contain them,
                  the mark of a development report) are listed, not hidden.
The catalogue sets A, D and C2 ran 4 neighbours per rung in the rehearsal and 32 in the trial
(the analysis of a test run refuses any other number), so for them the neighbour records of the
rehearsal must be a SUBSET of those of the trial, and tables and reports cannot be equal.
Only development orbits are read. No id is printed.
"""
import argparse
import csv
import json
import pathlib
import re

PAIRS = {"A": "dev_opened", "D": "dev_R3", "C2": "dev_R4", "L": "dev_L", "H": "dev_H", "U": "dev_U"}
SAME_N = ("L", "H", "U")
TIMING = re.compile(r"^(cpu|wall)|^seconds$|_seconds$|^cpu_per_period$")


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if not TIMING.search(k)}
    if isinstance(o, list):
        return [strip(v) for v in o]
    return o


def read_jsonl(p):
    out = {}
    if not p.exists():
        return None
    for line in p.read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            out[r["id"]] = strip(r)
    return out


def diff_paths(a, b, path=""):
    """Paths at which two JSON objects differ."""
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append(f"{path}/{k} (in one only)")
            else:
                out += diff_paths(a[k], b[k], f"{path}/{k}")
        return out
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        out = []
        for i, (x, y) in enumerate(zip(a, b)):
            out += diff_paths(x, y, f"{path}[{i}]")
        return out
    return [] if a == b or (a != a and b != b) else [path]


def norm_paths(paths):
    """Paths with list indices removed, as a sorted set."""
    return sorted({re.sub(r"\[\d+\]", "[]", p) for p in paths})


def compare_jsonl(t, r, name, subset_ok):
    a, b = read_jsonl(t / name), read_jsonl(r / name)
    if a is None and b is None:
        return None
    if a is None or b is None:
        return {"file": name, "exists_in_trial": a is not None, "exists_in_rehearsal": b is not None}
    common = set(a) & set(b)
    equal = sum(1 for i in common if a[i] == b[i])
    res = {"file": name, "trial": len(a), "rehearsal": len(b), "ids_in_both": len(common), "equal_outside_timing": equal,
           "rehearsal_ids_missing_in_trial": len(set(b) - set(a)), "trial_ids_not_in_rehearsal": len(set(a) - set(b))}
    if equal != len(common):
        bad = [i for i in common if a[i] != b[i]]
        res["fields_that_differ"] = norm_paths([p for i in bad[:50] for p in diff_paths(a[i], b[i])])
    res["verdict"] = ("EQUAL" if equal == len(common) == len(a) == len(b) else
                      "REHEARSAL IS A SUBSET, EQUAL" if subset_ok and equal == len(common) == len(b) else "DIFFERENT")
    return res


def compare_csv(t, r, name, drop=("set",)):
    if not (t / name).exists() or not (r / name).exists():
        return {"file": name, "exists_in_trial": (t / name).exists(), "exists_in_rehearsal": (r / name).exists()}
    ra, rb = list(csv.reader(open(t / name))), list(csv.reader(open(r / name)))
    ha, hb = ra[0], rb[0]
    res = {"file": name, "rows": [len(ra) - 1, len(rb) - 1], "columns": [len(ha), len(hb)], "same_columns_in_same_order": ha == hb,
           "bytes_equal": (t / name).read_bytes() == (r / name).read_bytes()}
    bad = set()
    if ha == hb and len(ra) == len(rb):
        for x, y in zip(ra[1:], rb[1:]):
            for c, u, v in zip(ha, x, y):
                if u != v and c not in drop:
                    bad.add(c)
        res["columns_that_differ_other_than_" + "_".join(drop)] = sorted(bad)
        res["verdict"] = "EQUAL" if not bad else "DIFFERENT"
    else:
        res["verdict"] = "DIFFERENT (shape)"
    return res


def compare_json(t, r, name, name_r=None):
    ft, fr = t / name, r / (name_r or name)
    if not ft.exists() or not fr.exists():
        return {"file": name, "exists_in_trial": ft.exists(), "exists_in_rehearsal": fr.exists()}
    a, b = json.loads(ft.read_text()), json.loads(fr.read_text())
    return {"file": name, "bytes_equal": ft.read_bytes() == fr.read_bytes(), "paths_that_differ": norm_paths(diff_paths(a, b))}


def sealed(d):
    out = {}
    for line in (d / "predictions.sha256").read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            sha, name = line.split("  ", 1)
            out[name.strip()] = sha
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("trial")
    ap.add_argument("rehearsal")
    ap.add_argument("--sets", default="A,D,C2,L,H,U")
    ap.add_argument("--json")
    a = ap.parse_args()
    T, R = pathlib.Path(a.trial), pathlib.Path(a.rehearsal)
    report = {"status": "DEVELOPMENT PHASE: trial of the test-run path on development orbits against the rehearsal on record; not a test result",
              "trial": str(T), "rehearsal": str(R), "sets": {}}
    for s in a.sets.split(","):
        t, r = T / s, R / PAIRS[s]
        same_n = s in SAME_N
        out = {"rehearsal_set": PAIRS[s], "neighbours_per_rung": "32 in both" if same_n else "32 in the trial, 4 in the rehearsal"}
        st, sr = sealed(t), sealed(r)
        out["prep_rows_of_selected_orbits_sha256_equal"] = st["prep_rows_of_selected_orbits"] == sr["prep_rows_of_selected_orbits"]
        out["predictions.csv"] = compare_csv(t, r, "predictions.csv")
        out["selection.json"] = compare_json(t, r, "selection.json")
        for f in ("labels.jsonl", "prep.jsonl", "predict.jsonl"):
            out[f] = compare_jsonl(t, r, f, False)
        for f in ("neighbours.jsonl", "neighbours_long.jsonl", "recheck_tol.jsonl"):
            c = compare_jsonl(t, r, f, not same_n)
            if c:
                out[f] = c
        if (t / "second_plan.json").exists() or (r / "second_plan.json").exists():
            out["second_plan.json"] = compare_json(t, r, "second_plan.json")
        for f in ("orbit_table.csv", "share_curves.csv"):
            out[f] = compare_csv(t, r, f)
        out["tables_meta.json"] = compare_json(t, r, "tables_meta.json")
        ja, jb = t / "analysis" / f"r3_analysis_{s}.json", r / "analysis" / f"r3_analysis_{PAIRS[s]}.json"
        if not jb.exists():
            cands = sorted((r / "analysis").glob("r3_analysis_*.json"))
            jb = cands[0] if cands else jb
        if ja.exists() and jb.exists():
            x, y = json.loads(ja.read_text()), json.loads(jb.read_text())

            def verdicts(o):
                return {"set": o["verdict"]["set"],
                        "orbit_level": (o.get("orbit_level") or o.get("orbit_level_not_made_verdict") or {}).get("verdict"),
                        "horizon": (o.get("horizon") or {}).get("verdict")}
            out["analysis"] = {"trial_file": ja.name, "rehearsal_file": jb.name, "verdicts_trial": verdicts(x), "verdicts_rehearsal": verdicts(y),
                               "verdicts_equal": verdicts(x) == verdicts(y), "paths_that_differ": norm_paths(diff_paths(x, y))}
            mark = "[DEVELOPMENT REHEARSAL on development orbits that stand in for the set; NOT a test result] "
            sx, sy = x["verdict"].get("sentence", ""), y["verdict"].get("sentence", "")
            out["analysis"]["sentence_equal_after_removing_the_development_mark"] = sx == sy.replace(mark, "")
        else:
            out["analysis"] = {"exists_in_trial": ja.exists(), "exists_in_rehearsal": jb.exists()}
        report["sets"][s] = out
    text = json.dumps(report, indent=1)
    if a.json:
        pathlib.Path(a.json).write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
