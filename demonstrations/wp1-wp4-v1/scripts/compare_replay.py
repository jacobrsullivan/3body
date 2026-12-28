#!/usr/bin/env python
"""Compare replayed WP1-WP4 outputs with the frozen evidence, value by value.

Verdicts
  IDENTICAL            every non-volatile value is equal (floats bit for bit)
  NUMERIC_CHANGE       same decision, gates and discrete values; some floats moved
                       (the largest move is reported, not judged, here)
  DISCRETE_DIFFERENCE  some non-numeric value differs
  DECISION_CHANGED     a status or a gate verdict differs
Differences listed in EXPLAINED are reported with their reason and do not fail
the run.  Anything else that differs in decision or discrete value does.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

# Wall-clock, host identity, tool versions and hashes of files that embed them.
VOLATILE = {
    "generated_utc",
    "evaluated_utc",
    "created_utc",
    "executed_utc",
    "runtime",
    "decision_runtime",
    "runtime_evidence",
    "results_sha256",
    "input_hashes",
    "elapsed_seconds",
    "map_path",
    "workers",
    "corrected_orbits_per_second",
    "generation_seconds",
    "stability_seconds",
    "total_seconds",
    "wall_seconds",
    "runtime_seconds",
    "duration_seconds",
    "path",
    "external_tools",
    "rebound_distribution_version",
    "rebound_version",
    "numpy_version",
    "python_version",
    "scipy_version",
}
# (file, substring of the location) -> why the difference is expected
EXPLAINED = {
    (
        "native_catalogue.json",
        "/catalogue_sha256",
    ): "hash of the whole payload; orbits are bit-identical, only Floquet eigenvalue diagnostics move "
    "with the linear-algebra backend",
    (
        "corpus_manifest.json",
        "/corpus_sha256",
    ): "hash of the parquet container (embeds writer metadata); the table contents are identical",
    (
        "native_catalogue_provenance.json",
        "/catalogue_file_sha256",
    ): "hash of the parquet container (embeds writer metadata); the table contents are identical",
    (
        "search_results.json",
        "/search/modes",
    ): "WP3-MULTI-CAND-v2 only: its 249 active columns span 75 functions, so a mode's coefficients are not "
    "unique; frozen and replayed coefficients define the same function (independent/verify_wp3.py)",
}
# (campaign, file) -> why the largest numerical change is not a changed result
NOTES = {
    (
        "wp1-catalogue-n3bp-validation",
        "native_catalogue.json",
    ): "orbits, masses and periods are bit-identical; only Floquet eigenvalue diagnostics move",
    (
        "wp3-multi-candidate-v1",
        "search_results.json",
    ): "a diagnostic projection for one left-out fold whose rank cut-off falls inside a continuum of singular values",
    (
        "wp3-multi-candidate-v2",
        "search_results.json",
    ): "coefficients of non-unique modes, see explained_differences",
    (
        "wp3-multi-candidate-v2-resolution-v2",
        "resolution_results.json",
    ): "sign flip of a fitted scale (-7.498 to +7.498): the overall sign of a mode is arbitrary",
}
# Asserted by the frozen scripts but not true on another host: never counted as passed.
WAIVED_GATES = {"decision_runtime_exact"}


def as_number(v):
    if isinstance(v, bool) or v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        try:
            return (
                float.fromhex(v)
                if v.lstrip("+-").startswith("0x")
                else (float(v) if any(c in v for c in ".e") else None)
            )
        except ValueError:
            return None
    return None


class Diff:
    def __init__(self):
        self.leaves = self.identical = self.numeric_changed = 0
        self.max_abs = 0.0
        self.max_at = None
        self.discrete = []

    def walk(self, a, b, where=""):
        if isinstance(a, dict) and isinstance(b, dict):
            for k in sorted(set(a) | set(b)):
                if k in VOLATILE or k.endswith("_seconds"):
                    continue
                if k not in a or k not in b:
                    self.discrete.append(f"{where}/{k}: present on one side only")
                else:
                    self.walk(a[k], b[k], f"{where}/{k}")
        elif isinstance(a, list) and isinstance(b, list):
            if len(a) != len(b):
                self.discrete.append(f"{where}: length {len(a)} != {len(b)}")
            for i, (x, y) in enumerate(zip(a, b)):
                name = (
                    x.get("case_id") or x.get("name") or i if isinstance(x, dict) else i
                )
                self.walk(x, y, f"{where}[{name}]")
        else:
            self.leaves += 1
            if a == b or (
                isinstance(a, float)
                and isinstance(b, float)
                and math.isnan(a)
                and math.isnan(b)
            ):
                self.identical += 1
                return
            x, y = as_number(a), as_number(b)
            if x is None or y is None:
                self.discrete.append(f"{where}: {str(a)[:80]!r} != {str(b)[:80]!r}")
                return
            self.numeric_changed += 1
            if abs(x - y) > self.max_abs:
                self.max_abs, self.max_at = abs(x - y), f"{where}: {x:.6g} -> {y:.6g}"


def load(path: Path):
    if path.suffix == ".json":
        return json.loads(path.read_text())
    if path.suffix == ".csv":
        with path.open() as h:
            rows = [dict(r) for r in csv.DictReader(h)]
        # row order carries no meaning; match rows by orbit identity
        return (
            sorted(rows, key=lambda r: r["catalog_id"])
            if rows and "catalog_id" in rows[0]
            else rows
        )
    import pyarrow.parquet as pq

    return pq.read_table(path).to_pylist()


def gates(d):
    out = {}
    if isinstance(d, dict):
        for key in ("gates", "readiness_gates"):
            for g in d.get(key) or []:
                if isinstance(g, dict) and "name" in g:
                    out[g["name"]] = g
    return out


def frozen_path(V: Path, campaign: str, name: str) -> Path | None:
    c = V / campaign.split("@")[0]
    for sub in ("results", "results/qualification", "data"):
        if (c / sub / name).is_file():
            return c / sub / name
    return None


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    p.add_argument("--replay", required=True)
    p.add_argument("--output", required=True)
    a = p.parse_args()
    V, rows, bad = Path(a.repo) / "validation-external", [], 0
    for f in sorted(Path(a.replay).glob("wp*/*")):
        if f.suffix not in (".json", ".csv", ".parquet") or f.name.endswith(
            "_portable_runtime.json"
        ):
            continue
        campaign, fz = f.parent.name, frozen_path(V, f.parent.name, f.name)
        if fz is None:
            rows.append(
                {
                    "campaign": campaign,
                    "file": f.name,
                    "verdict": "NO_FROZEN_COUNTERPART",
                }
            )
            continue
        A, B, d = load(fz), load(f), Diff()
        d.walk(A, B)
        ga, gb = gates(A), gates(B)
        flipped = sorted(
            n
            for n in set(ga) | set(gb)
            if (ga.get(n) or {}).get("passed") != (gb.get(n) or {}).get("passed")
        )
        sa, sb = ((x.get("status") if isinstance(x, dict) else None) for x in (A, B))
        explained = {}
        for (name, part), why in EXPLAINED.items():
            hit = [x for x in d.discrete if f.name == name and part in x]
            if name == "search_results.json" and campaign != "wp3-multi-candidate-v2":
                hit = []
            if hit:
                explained[part] = why
                d.discrete = [x for x in d.discrete if x not in hit]
        verdict = (
            "DECISION_CHANGED"
            if sa != sb or flipped
            else (
                "DISCRETE_DIFFERENCE"
                if d.discrete
                else "IDENTICAL" if not d.numeric_changed else "NUMERIC_CHANGE"
            )
        )
        bad += verdict in ("DECISION_CHANGED", "DISCRETE_DIFFERENCE")
        rows.append(
            {
                "campaign": campaign,
                "file": f.name,
                "verdict": verdict,
                "frozen_status": sa,
                "replay_status": sb,
                "gates_total": len(gb),
                "gates_passed": sum(
                    bool(g["passed"]) for n, g in gb.items() if n not in WAIVED_GATES
                ),
                "gates_waived": sorted(WAIVED_GATES & set(gb)),
                "gates_flipped": flipped,
                "values_compared": d.leaves,
                "values_identical": d.identical,
                "largest_absolute_change": d.max_abs,
                "largest_change_at": d.max_at,
                "note": NOTES.get((campaign, f.name)),
                "explained_differences": explained,
                "discrete_differences": d.discrete[:20],
                "discrete_difference_count": len(d.discrete),
            }
        )
        gate_text = f"{rows[-1]['gates_passed']}/{len(gb)}" + (
            " (1 waived)" if rows[-1]["gates_waived"] else ""
        )
        print(
            f"{verdict:20s} {campaign}/{f.name}  status={sb} gates={gate_text} "
            f"identical={d.identical}/{d.leaves} max|d|={d.max_abs:.3g} disc={len(d.discrete)}"
        )
        for x in d.discrete[:3]:
            print("      ", x[:220])
    Path(a.output).write_text(json.dumps(rows, indent=1) + "\n")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
