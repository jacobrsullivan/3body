"""Round 4: write ROUND4_FREEZE_MANIFEST.txt (the coordinator's script; LOGBOOK.md entries 33
(decision 17), 34 (point 17) and 35 (decision 9)).

The manifest holds checksum lines only, in the form "<SHA-256><two spaces><path>", paths
relative to the campaign folder (the pipeline's freeze guard refuses any other line; the reasons
stand in ROUND4_FREEZE_NOTES.md, which is itself a line).

What is listed, in this order:
  1. the paths of r4_lib.FREEZE_FILES of experiments/137_round4_test, in the order of that list;
  2. after them, sorted by path and without a path twice:
     - the single paths of experiments/139_round4_freeze/build_documents/notes/additional.json
       (the list from which section 6 of the freeze notes is built);
     - every file of the folders FOLDERS below, as they stand when the script runs;
     - the single paths SINGLE below.
LOGBOOK.md is not listed. The manifest does not list itself.

Run from the campaign folder:
    PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/139_round4_freeze/write_manifest.py --dry
    PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/139_round4_freeze/write_manifest.py
--dry prints the counts and writes nothing; --list prints the paths and writes nothing. Without --dry the script refuses if the manifest
exists already. It reads file bytes to hash them and parses no list, label or pilot file. It
computes nothing on an orbit.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "ROUND4_FREEZE_MANIFEST.txt"
ADDITIONAL = ROOT / "experiments/139_round4_freeze/build_documents/notes/additional.json"

FOLDERS = (
    "experiments/137_round4_test",
    "experiments/138_round4_pilot_runs",
    "experiments/139_round4_freeze",
    "results/139_round4_freeze",
    "results/133_round4_pilot/pilot",
    "notes/20_support_audit_seen",
    "notes/21_support_freeze_prep",
)
SINGLE = (
    "notes/20_round4_audit_seen.md",
    "notes/21_round4_lock_vs_pipeline.md",
    "PREPILOT_LOCK_ROUND4.sha256",
    "results/137_round4_test/rehearsal_dev/made_up_outcomes/BRANCHES.json",
    "results/137_round4_test/rehearsal_dev/_guard_trial/guard_trial.json",
    "results/137_round4_test/rehearsal_dev/_test_path_trial/test_path_trial.json",
)
NEVER = ("LOGBOOK.md", "ROUND4_FREEZE_MANIFEST.txt")
SKIP_NAMES = (".DS_Store",)
SKIP_PARTS = ("__pycache__", ".pytest_cache")


def sha256(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--list", action="store_true", help="print the paths and write nothing")
    a = ap.parse_args()

    sys.path.insert(0, str(ROOT / "experiments/137_round4_test"))
    import r4_lib as RL  # opens no file of a test family at import

    first = list(RL.FREEZE_FILES)
    rest = set()
    for row in json.loads(ADDITIONAL.read_text()):
        rest.add(row["path"])
    for folder in FOLDERS:
        base = ROOT / folder
        if not base.is_dir():
            raise SystemExit(f"REFUSED: folder {folder} does not exist")
        for p in sorted(base.rglob("*")):
            if not p.is_file() or p.is_symlink():
                continue
            if p.name in SKIP_NAMES or any(part in SKIP_PARTS for part in p.parts):
                continue
            rest.add(str(p.relative_to(ROOT)))
    rest.update(SINGLE)
    rest -= set(first)
    rest -= set(NEVER)
    paths = first + sorted(rest)

    if a.list:
        print("\n".join(paths))
        return 0
    problems = []
    if len(set(paths)) != len(paths):
        problems.append("a path stands twice")
    for rel in paths:
        if "  " in rel or rel != rel.strip() or "\n" in rel:
            problems.append(f"path with two spaces, an outer space or a line break: {rel!r}")
        elif not (ROOT / rel).is_file():
            problems.append(f"not a file: {rel}")
    if problems:
        raise SystemExit("REFUSED, nothing written:\n" + "\n".join(problems))

    lines = [f"{sha256(ROOT / rel)}  {rel}" for rel in paths]
    text = "\n".join(lines) + "\n"
    n_bytes = sum((ROOT / rel).stat().st_size for rel in paths)
    print(f"{len(paths)} lines: {len(first)} of r4_lib.FREEZE_FILES, {len(paths) - len(first)} further; "
          f"{n_bytes} bytes of listed files")
    if a.dry:
        print("dry run: nothing written; SHA-256 of the text that would be written begins "
              + hashlib.sha256(text.encode()).hexdigest()[:12])
        return 0
    if MANIFEST.exists():
        raise SystemExit(f"REFUSED: {MANIFEST.name} exists already; nothing written")
    MANIFEST.write_text(text)
    print(f"written: {MANIFEST.name}; its SHA-256 begins {sha256(MANIFEST)[:12]} (the full value is formed with shasum "
          "and entered in LOGBOOK.md by the coordinator after the pre-freeze check)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
