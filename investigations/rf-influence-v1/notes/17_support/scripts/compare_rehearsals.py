"""DEVELOPMENT PHASE. Compares two rehearsal folders of experiment 110 (development orbits): files byte for byte,
neighbour records outside the timing fields, seals. Prints counts only; no orbit id.
usage: python -B compare_rehearsals.py <folder a> <folder b> [set-name-map a:b,...]"""
import hashlib, json, pathlib, sys
a_root, b_root = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
names = dict(p.split(":") for p in sys.argv[3].split(",")) if len(sys.argv) > 3 else None
TIMING = ("cpu", "wall", "seconds", "started", "load")
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def recs(p):
    out = {}
    if p.exists():
        for line in p.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                out[r["id"]] = {k: v for k, v in r.items() if not any(t in k for t in TIMING)}
    return out
def strip_set(obj, drop=("set", "status", "phase")):
    if isinstance(obj, dict):
        return {k: strip_set(v, drop) for k, v in obj.items() if k not in drop}
    if isinstance(obj, list):
        return [strip_set(v, drop) for v in obj]
    return obj
tot = {"main": [0, 0], "long": [0, 0], "recheck": [0, 0]}
for an in sorted(p.name for p in a_root.iterdir() if p.is_dir() and (p / "predictions.csv").exists()):
    bn = names.get(an, None) if names else an
    if bn is None or not (b_root / bn / "predictions.csv").exists():
        print(f"{an}: not in the other folder"); continue
    a, b = a_root / an, b_root / bn
    row = [f"{an} / {bn}:"]
    for f in ("predictions.csv", "selection.json", "second_plan.json", "orbit_table.csv", "share_curves.csv", "predictions.sha256"):
        if not (a / f).exists() and not (b / f).exists():
            continue
        if not ((a / f).exists() and (b / f).exists()):
            row.append(f"{f} in one only"); continue
        same = sha(a / f) == sha(b / f)
        if not same and f in ("selection.json", "second_plan.json"):
            same2 = strip_set(json.loads((a / f).read_text())) == strip_set(json.loads((b / f).read_text()))
            row.append(f"{f} {'equal outside the keys set, status, phase' if same2 else 'DIFFERS'}")
        elif not same and f == "predictions.sha256":
            la = [l for l in (a / f).read_text().splitlines() if not l.startswith("# written")]
            lb = [l for l in (b / f).read_text().splitlines() if not l.startswith("# written")]
            row.append(f"{f} {'equal outside the line of the time' if la == lb else 'DIFFERS'}")
        else:
            row.append(f"{f} {'byte-identical' if same else 'DIFFERS'}")
    for key, f in (("main", "neighbours.jsonl"), ("long", "neighbours_long.jsonl"), ("recheck", "recheck_tol.jsonl")):
        ra, rb = recs(a / f), recs(b / f)
        common = set(ra) & set(rb)
        eq = sum(ra[i] == rb[i] for i in common)
        tot[key][0] += len(common); tot[key][1] += eq
        if ra or rb:
            row.append(f"{f}: {len(ra)} / {len(rb)} records, {len(common)} in both, {eq} equal outside timing fields")
    print(" | ".join(row))
print("totals (records in both, equal):", tot)
