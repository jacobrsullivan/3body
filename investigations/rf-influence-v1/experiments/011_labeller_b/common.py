"""Shared paths and helpers for experiment 011 (labeller B)."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "011_labeller_b"
A_CASE2 = ROOT / "results" / "labels_rung0" / "liliao_large__roadmap_case2.jsonl"
SEED = 20261224
WORKERS = 4

sys.path.insert(0, str(ROOT / "src"))

SLIM_KEYS = ("id", "dim", "masses", "q0", "v0", "period", "relative_rotation", "ic_strings")


def slim(rec):
    """Only what the labeller needs.  Catalogue stability fields ('given') are never passed on."""
    return {k: rec[k] for k in SLIM_KEYS if k in rec}


def read_jsonl(path):
    path = pathlib.Path(path)
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
