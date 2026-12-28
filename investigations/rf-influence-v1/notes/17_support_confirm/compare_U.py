"""DEVELOPMENT PHASE: the mirror's set U (development set dev_U) against the rehearsal on record."""
import json, pathlib, hashlib, sys
sys.dont_write_bytecode = True
import pandas as pd
ROOT = pathlib.Path("/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1")
M = pathlib.Path("/private/tmp/claude-501/s/728465154207/scratchpad/prefreeze-confirm/mirrorX/results/110_round3_test/test_run")
R = ROOT / "results/110_round3_test/rehearsal_dev_v4"
TIMING = ("wall", "cpu", "seconds", "started", "time", "pid", "host")
def rows(p):
    out = {}
    for l in p.read_text().splitlines():
        r = json.loads(l); out[r["id"]] = {k: v for k, v in r.items() if not any(t in k for t in TIMING)}
    return out
for mset, dset in (("U", "dev_U"), ("C2", "dev_R4")):
    a, b = M / mset, R / dset
    print(f"--- mirror set {mset} against rehearsal {dset}")
    print(" seal equal:", (a / "predictions.sha256").read_text().split() [0::2][:3] == (b / "predictions.sha256").read_text().split()[0::2][:3] if False else None, end="")
    sa = [l.split("  ")[0] for l in (a / "predictions.sha256").read_text().splitlines() if l.strip() and not l.startswith("#")]
    sb = [l.split("  ")[0] for l in (b / "predictions.sha256").read_text().splitlines() if l.strip() and not l.startswith("#")]
    print(" checksum lines (predictions, selection, prep rows) equal:", [x == y for x, y in zip(sa, sb)])
    pa, pb = pd.read_csv(a / "predictions.csv"), pd.read_csv(b / "predictions.csv")
    cols = [c for c in pa.columns if c != "set"]
    print(" predictions.csv equal outside the column 'set':", pa[cols].equals(pb[cols]), pa.shape)
    for f in ("neighbours.jsonl", "neighbours_long.jsonl", "recheck_tol.jsonl"):
        if (a / f).exists() and (b / f).exists():
            ra, rb = rows(a / f), rows(b / f)
            common = set(ra) & set(rb)
            eq = sum(1 for i in common if ra[i] == rb[i])
            print(f" {f}: mirror {len(ra)}, rehearsal {len(rb)}, common {len(common)}, equal outside timing fields {eq}")
    for f in ("orbit_table.csv", "share_curves.csv"):
        if (a / f).exists() and (b / f).exists():
            ta, tb = pd.read_csv(a / f), pd.read_csv(b / f)
            c = [x for x in ta.columns if x != "set"]
            same = ta.shape == tb.shape and ta[c].equals(tb[c])
            print(f" {f}: shapes {ta.shape} {tb.shape}; equal outside 'set': {same}")
    ja = list((a / "analysis").glob("r3_analysis_*.json")); jb = list((b / "analysis").glob("r3_analysis_*.json"))
    if ja and jb:
        x, y = json.loads(ja[0].read_text()), json.loads(jb[0].read_text())
        print(" verdicts:", x["verdict"]["set"], "|", y["verdict"]["set"], "| version", x.get("version"), "|", "freeze in report:", (x.get("inputs") or {}).get("freeze"))
