#!/usr/bin/env python
"""Build MANIFEST.json from data/raw/hristov/_download_log.tsv (written by download.sh).

One entry per downloaded file: url, local path (relative to the investigation root), bytes,
sha256, UTC retrieval time (`date -u` right after curl returned), HTTP status.
Text files produced locally from the PDFs (extract_pdf_text.sh) are listed under "derived".
"""
import hashlib
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.normpath(os.path.join(HERE, "..", "raw", "hristov"))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    files = []
    with open(os.path.join(RAW, "_download_log.tsv")) as fh:
        for line in fh:
            url, rel, code, when = line.rstrip("\n").split("\t")
            path = os.path.join(RAW, rel)
            files.append(
                {
                    "url": url,
                    "path": os.path.relpath(path, ROOT),
                    "bytes": os.path.getsize(path),
                    "sha256": sha256(path),
                    "retrieved_utc": when,
                    "http_status": int(code),
                }
            )
    derived = []
    ddir = os.path.join(RAW, "_derived")
    if os.path.isdir(ddir):
        for name in sorted(os.listdir(ddir)):
            path = os.path.join(ddir, name)
            derived.append(
                {
                    "path": os.path.relpath(path, ROOT),
                    "bytes": os.path.getsize(path),
                    "sha256": sha256(path),
                    "made_by": "data/hristov/extract_pdf_text.sh (pdftotext -layout)",
                }
            )
    by_site = {}
    for f in files:
        site = f["path"].split("/")[3] if f["path"].count("/") > 3 else "(root)"
        d = by_site.setdefault(site, {"files": 0, "bytes": 0})
        d["files"] += 1
        d["bytes"] += f["bytes"]
    manifest = {
        "source": "hristov",
        "base_url": "https://db2.fmi.uni-sofia.bg/",
        "user_agent": "research-client/1.0",
        "tool": subprocess.run(["curl", "--version"], capture_output=True, text=True).stdout.split("\n")[0],
        "paths_relative_to": "investigation root (the folder holding CHARTER.md)",
        "n_files": len(files),
        "total_bytes": sum(f["bytes"] for f in files),
        "retrieved_utc_first": min(f["retrieved_utc"] for f in files),
        "retrieved_utc_last": max(f["retrieved_utc"] for f in files),
        "per_subsite": by_site,
        "not_downloaded": "picture, plot and animation archives and per-orbit images (see PROVENANCE.md)",
        "files": files,
        "derived": derived,
    }
    out = os.path.join(HERE, "MANIFEST.json")
    with open(out, "w") as fh:
        json.dump(manifest, fh, indent=1)
    print("wrote", out, "files:", len(files), "bytes:", manifest["total_bytes"], "non-200:", sum(1 for f in files if f["http_status"] != 200))
    print(json.dumps(by_site, indent=1))


if __name__ == "__main__":
    main()
