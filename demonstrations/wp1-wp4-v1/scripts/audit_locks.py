#!/usr/bin/env python
"""Verify every WP1-WP4 lock against a chosen commit, without a checkout.

For each lock: the lock's own signature, and the SHA-256 of every file it pins as
stored in git at that commit.  By default each lock is checked at HEAD, and the
WP1Q-v1 lock additionally at its release tag v0.1.0-wp1, the last tagged commit
where it verifies (seven legacy files were edited afterwards).
"""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

EXPECTED_DRIFT = {
    "wp1_qualification_lock.json": {
        "src/python/analysis/independence_test.py",
        "src/python/coordinates/jacobi.py",
        "src/python/reduction/__init__.py",
        "src/python/reduction/rotation_reduction.py",
        "src/python/reduction/translation_reduction.py",
        "src/python/regularization/__init__.py",
        "src/python/regularization/ks_pairwise.py",
    }
}


class Tree:
    def __init__(self, repo, rev):
        self.rev, self.cache = rev, {}
        self.p = subprocess.Popen(
            ["git", "-C", repo, "cat-file", "--batch"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
        )
        self.files = subprocess.check_output(
            ["git", "-C", repo, "ls-tree", "-r", "--name-only", rev], text=True
        ).splitlines()

    def read(self, path):
        if path not in self.cache:
            self.p.stdin.write(f"{self.rev}:{path}\n".encode())
            self.p.stdin.flush()
            head = self.p.stdout.readline().decode().split()
            data = None
            if head[-1] != "missing":
                data = self.p.stdout.read(int(head[2]))
                self.p.stdout.read(1)
            self.cache[path] = data
        return self.cache[path]


def canonical(v):
    return json.dumps(
        v, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False
    ).encode()


def audit(repo, rev, only=None):
    t, rows = Tree(repo, rev), []
    for path in t.files:
        name = path.split("/")[-1]
        if not (
            path.startswith("validation-external/wp")
            and path.split("/")[1][2] in "1234"
            and name.endswith("_lock.json")
        ) or (only and name != only):
            continue
        lock = json.loads(t.read(path))
        key = next(
            k
            for k in (
                "lock_sha256",
                "candidate_lock_sha256",
                "specification_lock_sha256",
            )
            if k in lock
        )
        body = {k: v for k, v in lock.items() if k != key}
        signed = (
            key in lock and hashlib.sha256(canonical(body)).hexdigest() == lock[key]
        )
        pins = lock.get("file_hashes") or lock.get("prerequisite_file_hashes") or {}
        bad = sorted(
            f
            for f, h in pins.items()
            if t.read(f) is None or hashlib.sha256(t.read(f)).hexdigest() != h
        )
        drift_ok = bool(bad) and set(bad) == EXPECTED_DRIFT.get(name)
        rows.append(
            {
                "commit": rev,
                "lock": path,
                "signature_valid": signed,
                "files_pinned": len(pins),
                "files_changed": bad,
                "verdict": (
                    "FAIL"
                    if not signed or (bad and not drift_ok)
                    else "KNOWN_DRIFT_F1" if bad else "VERIFIED"
                ),
            }
        )
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    p.add_argument("--rev", default="HEAD")
    p.add_argument("--output", required=True)
    a = p.parse_args()
    rows = audit(a.repo, a.rev) + audit(
        a.repo, "v0.1.0-wp1", "wp1_qualification_lock.json"
    )
    for r in rows:
        if r["verdict"] != "VERIFIED" or r["commit"] != a.rev:
            print(
                r["verdict"],
                r["commit"],
                r["lock"],
                f"{len(r['files_changed'])} changed of {r['files_pinned']}",
            )
    count = {
        v: sum(r["verdict"] == v for r in rows)
        for v in ("VERIFIED", "KNOWN_DRIFT_F1", "FAIL")
    }
    print(count, "file pins checked:", sum(r["files_pinned"] for r in rows))
    Path(a.output).write_text(json.dumps(rows, indent=1) + "\n")
    return (
        1
        if count["FAIL"]
        or not any(
            r["commit"] == "v0.1.0-wp1" and r["verdict"] == "VERIFIED" for r in rows
        )
        else 0
    )


if __name__ == "__main__":
    sys.exit(main())
