"""DEVELOPMENT PHASE (26 December 2026). Support script of notes/16_prefreeze_repairs.md.

Reads the logs written through rp07_audit/sitecustomize.py and prints, relative to the campaign
folder: (1) files opened for reading that are NOT on experiments/110_round3_test/FREEZE_FILES.txt,
grouped by folder; (2) files of the freeze list that were opened for WRITING (must be none);
(3) which files of the freeze list were read.
    usage: python -B rp07_summarise.py <campaign folder> <clone> <log prefix> [--list-unlisted]
"""
import collections
import glob
import pathlib
import sys

root, clone, prefix = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve(), sys.argv[3]
listed = [ln.strip() for ln in (root / "experiments/110_round3_test/FREEZE_FILES.txt").read_text().splitlines() if ln.strip() and not ln.startswith("#")]
L = set(listed)
reads, writes = set(), set()
for f in glob.glob(prefix + ".*"):
    for line in open(f):
        mode, p = line.rstrip("\n").split("\t", 1)
        p = pathlib.Path(p)
        rel = None
        for base in (clone, root):
            try:
                rel = str(p.relative_to(base))
                break
            except ValueError:
                pass
        if rel is None or rel.startswith((".env/", "env/.")) or "__pycache__" in rel:
            continue
        (writes if mode == "w" else reads).add(rel)
print(f"processes logged: {len(glob.glob(prefix + '.*'))}; files of the campaign folder read: {len(reads)}; opened for writing: {len(writes)}")
print("freeze-list files opened for WRITING:", sorted(writes & L))
print(f"freeze-list files read: {len(reads & L)} of {len(L)}; not read in this run: {len(L - reads)}")
un = sorted(reads - L)
by = collections.Counter("/".join(r.split("/")[:2]) for r in un)
print(f"files read that are NOT on the freeze list: {len(un)}; by folder: {dict(by)}")
code = [r for r in un if r.endswith((".py", ".json", ".yml", ".txt", ".md", ".dat")) and not r.startswith(("results/110_round3_test/rehearsal", "results/110_round3_test/trial"))]
if "--list-unlisted" in sys.argv:
    for r in un:
        print("   ", r)
else:
    print("of them code, config or text outside the run folders:")
    for r in code:
        print("   ", r)
print("written (outside run folders):", sorted(w for w in writes if not w.startswith(("results/110_round3_test/trial", "results/110_round3_test/rehearsal")))[:40])
