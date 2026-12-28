"""Re-download the raw files of the source "liliao_large" and verify them against MANIFEST.json.

data/raw/ is git-ignored, so a fresh clone has no raw files. This script fetches each file with
curl (generic User-Agent, redirects followed) from the commit-pinned URL when the manifest has
one, otherwise from the recorded URL, and compares size and sha256 with the manifest.
The metadata snapshots (arXiv / Crossref / GitHub API answers) are live pages: their checksums
may legitimately differ on a later day; that is reported as a warning, not an error.

    python fetch.py            # download what is missing, verify everything
    python fetch.py --verify   # verify only, no network

Standard library only. The loader itself never touches the network.
"""
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
UA = "research-client/1.0"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    verify_only = "--verify" in sys.argv
    man = json.load(open(os.path.join(HERE, "MANIFEST.json")))
    bad = 0
    for e in man["files"]:
        path = os.path.join(ROOT, e["local_path"])
        live = "/metadata/" in e["local_path"]
        if not os.path.isfile(path):
            if verify_only:
                print("MISSING ", e["local_path"])
                bad += 1
                continue
            os.makedirs(os.path.dirname(path), exist_ok=True)
            url = e.get("pinned_url", e["url"])
            subprocess.run(["curl", "-sL", "-A", UA, "-o", path, url], check=True)
        ok = os.path.getsize(path) == e["bytes"] and sha256(path) == e["sha256"]
        if ok:
            print("ok      ", e["local_path"])
        elif live:
            print("CHANGED ", e["local_path"], "(live metadata page; warning only)")
        else:
            print("MISMATCH", e["local_path"])
            bad += 1
    print("all data files verified" if bad == 0 else f"{bad} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
