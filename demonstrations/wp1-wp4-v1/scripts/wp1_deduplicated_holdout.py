#!/usr/bin/env python
"""Does the WP1Q-v1 holdout still pass without the duplicated orbits?  (finding F6)

NASA/JPL serves the same orbits as 'northern' and 'southern' for the Saturn-Titan
L1 halo family.  The frozen corpus sampled both, so 20 of its 400 rows repeat
another row and some holdout orbits were also seen in development or calibration.

Part 1 removes every holdout row whose orbit also occurs in another split and
applies the project's own evaluator, gates and thresholds to what is left.
Part 2 builds the 20 missing southern orbits by the exact mirror symmetry
(z, vz) -> (-z, -vz) and runs the project's propagator on them for one period.

This analysis was designed after the duplicates were found; the thresholds are
the frozen ones and were not chosen here.
"""
import argparse
import csv
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

STATE = ("x", "y", "z", "vx", "vy", "vz")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    p.add_argument("--output", required=True)
    a = p.parse_args()
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from replay_campaigns import clone

    # The WP1Q-v1 lock verifies at its release tag, so everything runs there.
    work = tempfile.TemporaryDirectory(prefix="wp1-dedup-")
    R = clone(Path(a.repo).resolve(), Path(work.name).resolve() / "wp1", "v0.1.0-wp1")
    C = R / "validation-external/wp1-validation"
    sys.path[:0] = [str(R), str(C / "scripts")]
    rows = pq.read_table(C / "data/qualification/corpus.parquet").to_pylist()
    vec = np.array([[r[k] for k in STATE] + [r["period"]] for r in rows])

    same = [
        (i, j)
        for i in range(len(rows))
        for j in range(i + 1, len(rows))
        if rows[i]["mu"] == rows[j]["mu"] and np.abs(vec[i] - vec[j]).max() < 1e-6
    ]
    leaked = {
        rows[i if rows[i]["split"] == "holdout" else j]["catalog_id"]
        for i, j in same
        if (rows[i]["split"] == "holdout") != (rows[j]["split"] == "holdout")
    }
    out = {
        "corpus_rows": len(rows),
        "duplicate_pairs": len(same),
        "distinct_orbits": len(rows) - len(same),
        "duplicate_groups": sorted(
            {
                f"{rows[i]['system']} {rows[i]['family']} {rows[i]['lpoint']}"
                for i, _ in same
            }
        ),
        "holdout_rows": sum(r["split"] == "holdout" for r in rows),
        "holdout_rows_removed": len(leaked),
    }

    # Part 1: the project's evaluator on the reduced holdout.
    spec = importlib.util.spec_from_file_location(
        "_wp1_eval", C / "scripts/evaluate_qualification.py"
    )
    ev = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ev)
    ev.validate_result_identity = (
        lambda *args, **kw: None
    )  # it insists on the full split
    res = C / "results/qualification"
    with tempfile.TemporaryDirectory() as t:
        argv = [
            "evaluate",
            "--spec",
            str(C / "qualification_spec.json"),
            "--corpus-manifest",
            str(C / "data/qualification/corpus_manifest.json"),
            "--lock",
            str(C / "reports/wp1_qualification_lock.json"),
            "--split",
            "holdout",
            "--output",
            str(Path(t) / "e.json"),
        ]
        for name in ("float64", "oracle", "stability", "reconstruction"):
            with (res / f"holdout_{name}.csv").open() as h:
                reader = csv.DictReader(h)
                keep = [r for r in reader if r["catalog_id"] not in leaked]
            with (Path(t) / f"{name}.csv").open("w", newline="") as h:
                w = csv.DictWriter(h, reader.fieldnames)
                w.writeheader()
                w.writerows(keep)
            argv += [f"--{name}", str(Path(t) / f"{name}.csv")]
        sys.argv = argv
        try:
            ev.main()
        except SystemExit:
            pass  # non-zero when a gate fails; read the result below either way
        e = json.loads((Path(t) / "e.json").read_text())
    frozen = {
        g["name"]: g
        for g in json.loads((res / "holdout_evaluation.json").read_text())["gates"]
    }
    out["deduplicated_holdout"] = {
        "status": e["status"],
        "case_counts": e["case_counts"],
        "gates_passed": sum(g["passed"] for g in e["gates"]),
        "gates_total": len(e["gates"]),
        "gates": [
            {**g, "observed_with_duplicates": frozen[g["name"]]["observed"]}
            for g in e["gates"]
        ],
    }

    # Part 2: genuine southern orbits, never covered by the corpus.
    from src.python.integrators.ias15 import IAS15Integrator

    def one_period(mu, state, period):
        r = IAS15Integrator(mu, tolerance=1e-14).integrate(
            state, duration=period, output_interval=period
        )
        if not r.success or not np.all(np.isfinite(r.states_corotating)):
            raise RuntimeError(f"propagation failed: {r.message}")
        return np.asarray(r.states_corotating[-1], dtype=float)

    index = sorted({i if rows[i]["branch"] == "S" else j for i, j in same})
    worst_mirror = worst_closure = 0.0
    for i in index:
        r = rows[i]
        north = vec[i, :6]
        south = north * np.array([1, 1, -1, 1, 1, -1])
        ends = [one_period(r["mu"], state, r["period"]) for state in (north, south)]
        worst_mirror = max(
            worst_mirror, float(np.abs(ends[1] * [1, 1, -1, 1, 1, -1] - ends[0]).max())
        )
        worst_closure = max(worst_closure, float(np.abs(ends[1] - south).max()))
    out["southern_orbits"] = {
        "count": len(index),
        "criterion": "one-period closure <= 1e-6, mirror difference <= 1e-9",
        "closure_max": worst_closure,
        "difference_from_mirrored_north_max": worst_mirror,
        "passed": len(index) == 20 and worst_closure <= 1e-6 and worst_mirror <= 1e-9,
    }
    work.cleanup()
    out["passed"] = e["status"] == "PASS" and out["southern_orbits"]["passed"]
    Path(a.output).write_text(json.dumps(out, indent=1) + "\n")
    print(
        json.dumps(
            {k: v for k, v in out.items() if k != "deduplicated_holdout"}, indent=1
        )
    )
    print(
        "deduplicated holdout:",
        e["status"],
        out["deduplicated_holdout"]["gates_passed"],
        "/",
        len(e["gates"]),
        e["case_counts"],
    )
    return 0 if out["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
