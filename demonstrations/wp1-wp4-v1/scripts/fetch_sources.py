#!/usr/bin/env python
"""Fetch the published papers that the WP4 (and SO(3) leaf) campaigns read.

The repository pins each paper by SHA-256 but does not redistribute it.  One
publisher URL (Boucher-Weil) stopped serving the PDF, so archive.org copies are
listed as fallbacks.  A download is accepted only if its hash equals the value
frozen in the campaign's own source manifest; otherwise this script fails.
"""
import argparse
import concurrent.futures as cf
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

NAMES = {  # frozen source_id -> file name expected by replay_campaigns.py
    "tsygvintsev-2001-nve": "tsygvintsev-2001.pdf",
    "tsygvintsev-2007-exceptional-cases": "tsygvintsev-2007.pdf",
    "boucher-weil-planar-threebody": "boucher-weil.pdf",
    "morales-ramis-2001-foundation": "morales-ramis-2001.pdf",
    "marsden-weinstein-1974": "marsden-weinstein-1974.pdf",
    "dullin-montgomery-2025": "dullin-montgomery-2025.pdf",
    "ciftci-waalkens-2010": "ciftci-waalkens-2010.pdf",
    "moeckel-montgomery-2012": "moeckel-montgomery-2012.pdf",
}
MANIFESTS = ("wp4-mr-repl-v1", "wp4-lift-ni-v2", "wp2-so3-leaf-v1")


def candidates(url: str) -> list[str]:
    return [url] + [
        f"https://web.archive.org/web/{t}id_/{url}"
        for t in ("20230522083006", "20220120052136", "2023")
    ]


def fetch(url: str, want: str, dest: Path) -> str:
    if dest.is_file() and hashlib.sha256(dest.read_bytes()).hexdigest() == want:
        return "already present"
    notes = []
    for u in candidates(url):
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
            data = urllib.request.urlopen(req, timeout=60).read()
        except Exception as e:  # try the next mirror
            notes.append(f"{u}: {e}")
            continue
        got = hashlib.sha256(data).hexdigest()
        if got == want:
            dest.write_bytes(data)
            return "ok " + u
        notes.append(f"{u}: hash {got[:12]} != {want[:12]}")
    raise RuntimeError("; ".join(notes))


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    p.add_argument("--dest", required=True)
    a = p.parse_args()
    dest = Path(a.dest)
    dest.mkdir(parents=True, exist_ok=True)
    todo = {}
    for m in MANIFESTS:
        data = json.loads(
            (
                Path(a.repo) / f"validation-external/{m}/sources/manifest.json"
            ).read_text()
        )
        for s in data["sources"]:
            if s["source_id"] in NAMES:
                todo[NAMES[s["source_id"]]] = (s["download_url"], s["download_sha256"])
    failed = 0
    with cf.ThreadPoolExecutor(4) as ex:
        fs = {ex.submit(fetch, u, h, dest / n): n for n, (u, h) in todo.items()}
        for f in cf.as_completed(fs):
            try:
                print(f"{fs[f]:32s} {f.result()}")
            except Exception as e:
                failed += 1
                print(f"{fs[f]:32s} FAILED {e}")
    return 1 if failed or len(todo) != len(NAMES) else 0


if __name__ == "__main__":
    sys.exit(main())
