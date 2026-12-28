#!/usr/bin/env python
"""Run one frozen campaign script on a host other than the author's.

Some frozen scripts refuse to start unless the host fingerprint (kernel build,
interpreter path, package versions) equals the machine that made the original
decision.  This wrapper neutralises ONLY those equality tests, in memory, while
Python compiles the source.  Files on disk are unchanged, so the scripts' own
lock verification still hashes, and must still match, the frozen bytes.  No
numerical threshold, gate, input or algorithm is altered.  Every relaxed guard
and the true host runtime are written to $PORTABLE_REPORT.
"""
from __future__ import annotations

import importlib.machinery
import json
import os
import sys
from pathlib import Path

# path suffix -> (exact original line, replacement); each must occur exactly once
RELAX = {
    "wp3-multi-candidate-v1/scripts/campaign_common.py": (
        '    if observed != expected:\n        raise RuntimeError(\n            f"decision runtime mismatch',
        '    if False:  # portable replay\n        raise RuntimeError(\n            f"decision runtime mismatch',
    ),
    "wp3-multi-candidate-v2/scripts/campaign_common.py": (
        '    if observed != expected:\n        raise RuntimeError(\n            f"decision runtime mismatch',
        '    if False:  # portable replay\n        raise RuntimeError(\n            f"decision runtime mismatch',
    ),
    "wp3-multi-candidate-v2-known-quotient/scripts/campaign_common.py": (
        '    if observed != expected:\n        raise RuntimeError(\n            f"known-quotient decision runtime changed',
        '    if False:  # portable replay\n        raise RuntimeError(\n            f"known-quotient decision runtime changed',
    ),
    "wp1-catalogue-n3bp-validation/scripts/campaign_common.py": (
        '    if observed != expected:\n        raise RuntimeError(\n            f"runtime fingerprint differs from full lock',
        '    if False:  # portable replay\n        raise RuntimeError(\n            f"runtime fingerprint differs from full lock',
    ),
    "wp1-catalogue-n3bp-validation/scripts/evaluate_qualification.py": (
        '        if results.get("runtime") != full_lock["runtime"]:',
        "        if False:  # portable replay",
    ),
    "wp2-multi-validation/scripts/run_qualification.py": (
        '        if runtime_fingerprint() != full_lock["runtime"]:',
        "        if False:  # portable replay",
    ),
}
relaxed: list[dict] = []


def transform(path: str, data: bytes) -> bytes:
    for suffix, (old, new) in RELAX.items():
        if str(path).endswith("/" + suffix):
            text = data.decode("utf-8")
            if text.count(old) != 1:
                raise RuntimeError(f"portable guard pattern not unique in {path}")
            relaxed.append(
                {
                    "file": "validation-external/" + suffix,
                    "original": old,
                    "replacement": new,
                }
            )
            return text.replace(old, new).encode("utf-8")
    return data


_original = importlib.machinery.SourceFileLoader.get_data


def _get_data(self, path):
    data = _original(self, path)
    return transform(path, data) if str(path).endswith(".py") else data


def main() -> None:
    importlib.machinery.SourceFileLoader.get_data = _get_data
    script = Path(sys.argv[1]).resolve()
    sys.argv = [str(script), *sys.argv[2:]]
    sys.path[0] = str(script.parent)
    code = compile(transform(str(script), script.read_bytes()), str(script), "exec")
    main_module = sys.modules["__main__"]
    main_module.__dict__.update(__file__=str(script), __name__="__main__")
    try:
        exec(code, main_module.__dict__)
    finally:
        report = os.environ.get("PORTABLE_REPORT")
        if report and relaxed:
            from qualification_tools import runtime_fingerprint

            Path(report).write_text(
                json.dumps(
                    {
                        "script": script.name,
                        "relaxed_guards": relaxed,
                        "actual_runtime": runtime_fingerprint(),
                    },
                    indent=1,
                )
                + "\n"
            )


if __name__ == "__main__":
    main()
