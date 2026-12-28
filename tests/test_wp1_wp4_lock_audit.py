"""Re-hash every file pinned by every WP1-WP4 lock.

The WP1Q-v1 lock is a recorded exception: seven legacy files were edited after
its release tag.  The test fails if that list grows or shrinks, or if any other
lock stops verifying.
"""

import importlib.util
from pathlib import Path
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "demonstrations/wp1-wp4-v1/scripts/audit_locks.py"
_spec = importlib.util.spec_from_file_location("_wp1_wp4_audit_locks", SCRIPT)
AUDIT = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(AUDIT)


def _has(rev: str) -> bool:
    return (
        subprocess.run(
            [
                "git",
                "-C",
                str(ROOT),
                "rev-parse",
                "-q",
                "--verify",
                f"{rev}^{{commit}}",
            ],
            capture_output=True,
        ).returncode
        == 0
    )


pytestmark = pytest.mark.skipif(not _has("HEAD"), reason="needs a git checkout")


def test_all_wp1_wp4_locks_verify_at_head():
    rows = AUDIT.audit(str(ROOT), "HEAD")
    assert len(rows) == 45
    assert [r["lock"] for r in rows if r["verdict"] == "FAIL"] == []
    drift = [r["lock"].rsplit("/", 1)[1] for r in rows if r["verdict"] != "VERIFIED"]
    assert drift == ["wp1_qualification_lock.json"]


def test_wp1_lock_verifies_at_its_release_tag():
    if not _has("v0.1.0-wp1"):
        pytest.skip("release tags not fetched")
    (row,) = AUDIT.audit(str(ROOT), "v0.1.0-wp1", "wp1_qualification_lock.json")
    assert row["verdict"] == "VERIFIED"
    assert row["files_pinned"] == 183
