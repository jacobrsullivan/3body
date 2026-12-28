#!/usr/bin/env python
"""Show that the replay tooling rejects tampering (every case below must be refused).

All tampering happens in a temporary clone.  Case 0 is the untampered control:
the same command must succeed, otherwise a refusal would prove nothing.
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from replay_campaigns import clone, head  # noqa: E402

KS = "validation-external/wp2-ks-validation"
MR = "validation-external/wp4-mr-ni-v2"


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", default=str(HERE.parents[2]))
    p.add_argument("--pdf-dir", required=True)
    p.add_argument("--output", required=True)
    a = p.parse_args()
    rows = []

    def record(name, expect_ok, ok, detail=""):
        rows.append(
            {
                "case": name,
                "expected": "accepted" if expect_ok else "refused",
                "observed": "accepted" if ok else "refused",
                "passed": ok == expect_ok,
                "detail": detail.strip()[-300:],
            }
        )
        print("PASS" if ok == expect_ok else "FAIL", name, "->", rows[-1]["observed"])

    with tempfile.TemporaryDirectory(prefix="wp1-wp4-tamper-") as t:
        T = Path(t).resolve()
        R = clone(Path(a.repo).resolve(), T / "repo", head(Path(a.repo)))

        def replay(only, out, pdf=a.pdf_dir):
            r = subprocess.run(
                [
                    sys.executable,
                    str(HERE / "replay_campaigns.py"),
                    "--repo",
                    str(R),
                    "--out",
                    str(R / "build" / out),
                    "--pdf-dir",
                    str(pdf),
                    "--only",
                    only,
                ],
                capture_output=True,
                text=True,
            )
            logs = "".join(
                f.read_text()[-300:] for f in (R / "build" / out / "logs").glob("*.log")
            )
            return r.returncode == 0, logs if r.returncode else ""

        def compare(out):
            r = subprocess.run(
                [
                    sys.executable,
                    str(HERE / "compare_replay.py"),
                    "--repo",
                    str(R),
                    "--replay",
                    str(R / "build" / out),
                    "--output",
                    str(T / "c.json"),
                ],
                capture_output=True,
                text=True,
            )
            return r.returncode == 0, "\n".join(
                x
                for x in r.stdout.splitlines()
                if not x.startswith(("IDENT", "NUMERIC"))
            )

        def edit(path, old, new):
            f = R / path
            s = f.read_text()
            assert old in s, (path, old)
            f.write_text(s.replace(old, new, 1))
            return lambda: f.write_text(s)

        ok, d = replay("wp2-ks-validation:holdout", "k0")
        record("0a untampered holdout replay", True, ok, d)
        ok, d = compare("k0")
        record("0b untampered comparison", True, ok, d)
        ok, d = replay("wp4-mr-ni-v2:execute", "m0")
        record("0c untampered WP4 replay", True, ok, d)

        undo = edit("src/python/ks/canonical.py", "import", "import  ")
        ok, d = replay("wp2-ks-validation:holdout", "k1")
        record("1 one extra space in frozen source code", False, ok, d)
        undo()
        undo = edit(f"{KS}/data/qualification_corpus.json", "1", "2")
        ok, d = replay("wp2-ks-validation:holdout", "k2")
        record("2 one digit changed in the frozen corpus", False, ok, d)
        undo()
        lock = f"{KS}/reports/wp2_ks_qualification_lock.json"
        undo = edit(lock, "WP2KSQ-v1-dc4b", "WP2KSQ-v1-dc4c")
        ok, d = replay("wp2-ks-validation:holdout", "k3")
        record("3 lock file itself edited", False, ok, d)
        undo()

        ev = R / "build/k0/wp2-ks-validation/holdout_evaluation.json"
        good = ev.read_text()
        data = json.loads(good)
        data["gates"][0]["passed"] = False
        ev.write_text(json.dumps(data))
        ok, d = compare("k0")
        record("4 one gate verdict flipped in a replayed result", False, ok, d)
        data = json.loads(good)
        data["corpus_sha256"] = "0" * 64
        ev.write_text(json.dumps(data))
        ok, d = compare("k0")
        record("5 replayed result refers to a different corpus", False, ok, d)
        ev.write_text(good)

        pdf = T / "pdf"
        pdf.mkdir()
        for f in Path(a.pdf_dir).glob("*.pdf"):
            (pdf / f.name).write_bytes(f.read_bytes())
        with (pdf / "tsygvintsev-2007.pdf").open("ab") as h:
            h.write(b"\n")
        ok, d = replay("wp4-mr-ni-v2:execute", "m1", pdf)
        record("6 one byte appended to a cited source paper", False, ok, d)

        r = subprocess.run(
            [
                sys.executable,
                str(HERE / "audit_locks.py"),
                "--repo",
                str(R),
                "--rev",
                "v0.1.0-wp1",
                "--output",
                str(T / "l.json"),
            ],
            capture_output=True,
            text=True,
        )
        record("7a lock audit at an intact commit", True, r.returncode == 0, r.stdout)
        (R / "src/python/ks/canonical.py").write_text("# tampered\n")
        subprocess.run(
            [
                "git",
                "-C",
                str(R),
                "-c",
                "user.name=t",
                "-c",
                "user.email=t@example.invalid",
                "commit",
                "-qam",
                "tamper",
            ],
            check=True,
        )
        r = subprocess.run(
            [
                sys.executable,
                str(HERE / "audit_locks.py"),
                "--repo",
                str(R),
                "--output",
                str(T / "l.json"),
            ],
            capture_output=True,
            text=True,
        )
        record(
            "7b lock audit after a frozen file is replaced",
            False,
            r.returncode == 0,
            r.stdout.splitlines()[0] if r.stdout else r.stderr,
        )
    out = {"cases": rows, "all_passed": all(r["passed"] for r in rows)}
    Path(a.output).write_text(json.dumps(out, indent=1) + "\n")
    return 0 if out["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
