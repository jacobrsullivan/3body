#!/usr/bin/env python
"""Does the WP1Q-v1 computation ever load a file that changed after its lock?

Runs each of the four WP1Q-v1 computing scripts plus the evaluator's imports at
the current commit and lists every repository module each one loads.  Finding F1
is harmless to the WP1 result only if that list is disjoint from the drifted files.
"""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
p.add_argument("--output", required=True)
a = p.parse_args()
R = Path(a.repo).resolve()
C = R / "validation-external/wp1-validation"
lock = json.loads((C / "reports/wp1_qualification_lock.json").read_text())[
    "file_hashes"
]
drifted = sorted(
    f for f, h in lock.items() if hashlib.sha256((R / f).read_bytes()).hexdigest() != h
)
# -X importtime is not enough: worker code imports lazily, so execute real cases.
CODE = """
import runpy, sys, json, atexit
from pathlib import Path
root, out, script = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path[:0] = [root, str(Path(script).parent)]
sys.argv = [script] + sys.argv[4:]
def dump():
    files = {str(Path(m.__file__).resolve().relative_to(root)) for m in list(sys.modules.values())
             if getattr(m, '__file__', None) and Path(m.__file__).resolve().is_relative_to(root)}
    Path(out).write_text(json.dumps(sorted(files)))
atexit.register(dump)
runpy.run_path(script, run_name='__main__')
"""
import tempfile

loaded = {}
with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    base = [
        "--spec",
        str(C / "qualification_spec.json"),
        "--corpus",
        str(C / "data/qualification/corpus.parquet"),
        "--split",
        "calibration",
    ]
    for name, extra in (
        ("float64", ["--workers", "1"]),
        ("oracle", []),
        ("stability", ["--workers", "1"]),
        (
            "reconstruction",
            ["--workers", "1", "--float64-results", str(t / "float64.csv")],
        ),
    ):
        s = C / f"scripts/run_qualification_{name}.py"
        subprocess.run(
            [
                sys.executable,
                "-c",
                CODE,
                str(R),
                str(t / f"{name}.json"),
                str(s),
                *base,
                *extra,
                "--output",
                str(t / f"{name}.csv"),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        loaded[name] = json.loads((t / f"{name}.json").read_text())
allmods = sorted(set().union(*loaded.values()))
result = {
    "drifted_files": drifted,
    "repository_modules_loaded": allmods,
    "drifted_and_loaded": sorted(set(drifted) & set(allmods)),
    "passed": bool(allmods) and not set(drifted) & set(allmods),
}
Path(a.output).write_text(json.dumps(result, indent=1) + "\n")
print(json.dumps(result, indent=1))
sys.exit(not result["passed"])
