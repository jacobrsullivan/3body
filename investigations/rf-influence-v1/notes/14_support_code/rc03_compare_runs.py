"""DEVELOPMENT PHASE. Red-team check (label redteam-code, 26 December 2026): two run folders of the
rehearsal on development orbits are compared file by file. Nothing here is a test result.

Usage (from the campaign folder; a few seconds):
    .env/bin/python -I notes/14_support_code/rc03_compare_runs.py <folder A> <folder B> <out.json> [set ...]

For each set: predictions.csv, selection.json, second_plan.json, orbit_table.csv and
share_curves.csv byte for byte; neighbours.jsonl, neighbours_long.jsonl and recheck_tol.jsonl
record by record (every field except the timing fields); the verdict and the bar statistics of
the analysis report.
"""
import hashlib
import json
import pathlib
import sys

TIMING = ("cpu_integrate", "cpu_indicators", "cpu_linear", "cpu_total", "wall_seconds", "seconds", "cpu_seconds", "cpu")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if k not in TIMING}
    if isinstance(o, list):
        return [strip(v) for v in o]
    return o


def records(p):
    out = {}
    if not p.exists():
        return None
    for line in p.open():
        line = line.strip()
        if line:
            r = json.loads(line)
            out.setdefault(r["id"], []).append(json.dumps(strip(r), sort_keys=True))
    return out


def main():
    a, b, outp = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
    sets = sys.argv[4:] or sorted(d.name for d in a.iterdir() if d.is_dir() and (b / d.name).is_dir())
    res = {"status": "DEVELOPMENT PHASE: comparison of two rehearsal runs on development orbits", "A": str(a), "B": str(b), "sets": {}}
    for s in sets:
        e = {}
        for f in ("predictions.csv", "selection.json", "second_plan.json", "orbit_table.csv", "share_curves.csv"):
            sa, sb = sha(a / s / f), sha(b / s / f)
            e[f] = "absent in both" if sa is None and sb is None else ("byte-identical" if sa == sb else "DIFFER")
        if e["selection.json"] == "DIFFER":
            ja, jb = json.loads((a / s / "selection.json").read_text()), json.loads((b / s / "selection.json").read_text())
            e["selection.json keys that differ"] = sorted(k for k in set(ja) | set(jb) if ja.get(k) != jb.get(k))
        for f in ("neighbours.jsonl", "neighbours_long.jsonl", "recheck_tol.jsonl", "prep.jsonl", "predict.jsonl", "labels.jsonl"):
            ra, rb = records(a / s / f), records(b / s / f)
            if ra is None and rb is None:
                e[f] = "absent in both"
                continue
            if ra is None or rb is None:
                e[f] = "absent in one"
                continue
            dup = sum(1 for v in ra.values() if len(v) > 1) + sum(1 for v in rb.values() if len(v) > 1)
            diff = [k for k in set(ra) & set(rb) if ra[k][-1] != rb[k][-1]]
            fields = set()
            for k in diff[:200]:
                x, y = json.loads(ra[k][-1]), json.loads(rb[k][-1])
                fields |= {q for q in set(x) | set(y) if x.get(q) != y.get(q)}
            e[f] = {"records_A": len(ra), "records_B": len(rb), "ids_only_in_one": len(set(ra) ^ set(rb)), "ids_with_a_duplicate_line": dup,
                    "records_that_differ_outside_timing": len(diff), "fields_that_differ": sorted(fields)}
        for name in ("A", "D", "C2", "L", "H", "U"):
            fa, fb = a / s / "analysis" / f"r3_analysis_{name}.json", b / s / "analysis" / f"r3_analysis_{name}.json"
            if fa.exists() and fb.exists():
                ja, jb = json.loads(fa.read_text()), json.loads(fb.read_text())
                e["analysis"] = {"design": name, "verdict_A": ja["verdict"]["set"], "verdict_B": jb["verdict"]["set"],
                                 "bar_statistics_equal": ja.get("bar_statistics") == jb.get("bar_statistics"),
                                 "candidates_equal": ja.get("candidates") == jb.get("candidates"),
                                 "keys_that_differ": sorted(k for k in set(ja) | set(jb) if ja.get(k) != jb.get(k))}
        res["sets"][s] = e
        print("DEVELOPMENT PHASE:", s, json.dumps(e)[:1500], flush=True)
    outp.write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
