"""Shared read-only helpers of the recomputation part a_seals_audit (protocol 8.4 step 5 (a)).

Nothing here imports the frozen pipeline. Every function only reads files of the campaign
folder; outputs are written by the calling scripts into
results/110_round3_test/recompute/a_seals_audit/ only.
"""
import hashlib
import json
import os
import pathlib
import re

if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("RFI_UNSEAL_LOCKBOX is set; this recomputation never runs with it")

ROOT = pathlib.Path(__file__).resolve().parents[3]
assert (ROOT / "PROTOCOL_ROUND3.md").exists() and (ROOT / "LOGBOOK.md").exists(), ROOT
TEST = ROOT / "results" / "110_round3_test" / "test_run"
OUT = ROOT / "results" / "110_round3_test" / "recompute" / "a_seals_audit"
SETS = ["A", "D", "C2", "L", "H", "U"]
HEX = r"[0-9a-f]{64}"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            b = fh.read(1 << 22)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def read_jsonl(path):
    out = []
    with open(path) as fh:
        for n, line in enumerate(fh, 1):
            if line.strip():
                out.append(json.loads(line))
    return out


def logbook_entry(n):
    """Text of entry n of LOGBOOK.md (from its heading to the next entry heading)."""
    text = (ROOT / "LOGBOOK.md").read_text()
    heads = [(m.start(), int(m.group(1))) for m in re.finditer(r"^## \d{4}-\d\d-\d\d, entry (\d+):", text, re.M)]
    for i, (pos, k) in enumerate(heads):
        if k == n:
            end = heads[i + 1][0] if i + 1 < len(heads) else len(text)
            return text[pos:end]
    raise SystemExit(f"entry {n} not found in LOGBOOK.md")


def write_out(name, text):
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / name
    p.write_text(text)
    return p
