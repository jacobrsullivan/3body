"""Experiment 071, check (1) LEAKS: is the sample a function of (labels, seed) only, and is the
stored run internally consistent?

    .env/bin/python experiments/071_regular_pilot_verify/02_sample_and_provenance.py

For each pilot run folder:
  1. strata populations recomputed from labels.jsonl (margin only);
  2. the stratified sample re-drawn with an independent re-implementation of the written rule
     (generator seeded by (seed, crc32 of "source:subset", stratum index); numpy choice without
     replacement from the sorted ids) and compared with sample.json;
  3. block edges recomputed from the masses of the catalogue (rfi.catalog.load, development tier)
     as terciles of m1/m3 and the median of m2/m3;
  4. every neighbour run belongs to a sampled orbit; no orbit missing, none extra, no duplicate
     run id, 160 runs per orbit, every run has the configured parameters;
  5. order of events from stages.jsonl and file times: sample fixed before any neighbour run;
  6. code and config checksums stored in config_used.json against the files now on disk;
  7. which fields of the predictor side (prep.jsonl: label, scores, features) could depend on a
     neighbour integration: checked by reading the code (README), and here by confirming that
     prep.jsonl was complete before the first neighbour run started.
Output: results/071_regular_pilot_verify/sample_check.json
"""
from __future__ import annotations

import collections
import hashlib
import json
import math
import os
import time
import zlib

import v_common as V
from v_common import OUT, PILOT_EXP, ROOT

import numpy as np  # noqa: E402


def stratum_of(margin, strata):
    if margin is None or not math.isfinite(margin) or margin == 0.0:
        return None
    for s in strata:
        lo, hi = s["lo"], s["hi"]
        ok_lo = True if lo is None else (margin >= lo if s["lo_closed"] else margin > lo)
        ok_hi = True if hi is None else (margin <= hi if s["hi_closed"] else margin < hi)
        if ok_lo and ok_hi:
            return s["name"]
    return None


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    from rfi import catalog
    cfg = json.loads((PILOT_EXP / "config_pilot.json").read_text())
    out = {"config_sha256_now": sha(PILOT_EXP / "config_pilot.json")}
    for name, d in V.FAMILIES.items():
        res = {}
        used = json.loads((d / "config_used.json").read_text())
        sample = json.loads((d / "sample.json").read_text())
        labels = {r["id"]: r for r in V.read_jsonl(d / "labels.jsonl")}
        res["labels_rows"], res["labels_unique_ids"] = sum(1 for _ in open(d / "labels.jsonl")), len(labels)
        res["labels_with_error"] = int(sum(bool(r.get("error")) for r in labels.values()))
        res["labels_margin_none_or_nan"] = int(sum(r.get("margin") is None or not math.isfinite(r["margin"]) for r in labels.values()))
        # 1, 2: strata and the draw
        by = collections.defaultdict(list)
        for i, r in labels.items():
            by[stratum_of(r.get("margin"), cfg["sample"]["strata"])].append(i)
        pop = {s["name"]: len(by[s["name"]]) for s in cfg["sample"]["strata"]}
        res["population_recomputed"], res["population_matches"] = pop, pop == sample["population"]
        res["not_in_any_stratum"] = len(by[None])
        mine = []
        for i, s in enumerate(cfg["sample"]["strata"]):
            ids = sorted(by[s["name"]])
            take = min(cfg["sample"]["n_per_stratum"], len(ids))
            rng = np.random.default_rng(np.random.SeedSequence(
                [int(cfg["seed"]), zlib.crc32(f"liliao_large:{name}".encode()), i]))
            if take:
                mine += [(ids[j], s["name"], order) for order, j in enumerate(rng.choice(len(ids), take, replace=False))]
        theirs = [(s["id"], s["stratum"], s["draw"]) for s in sample["sample"]]
        res["sample_size"], res["sample_redrawn_identical"] = len(theirs), mine == theirs
        # how close to a stratum edge do the labels sit (a relabelling could move the sample)
        edges = [1e-4, 1e-3, 1e-2, 1e-1]
        marg = np.array([abs(r["margin"]) for r in labels.values() if r.get("margin") is not None])
        res["family_orbits_within_1e-9_relative_of_an_edge"] = int(sum(np.sum(np.abs(marg / e - 1) < 1e-9) for e in edges))
        res["family_orbits_abs_margin_below_1e-9"] = int(np.sum(marg < 1e-9))
        # how slow are the slowest linear instabilities of the family (e-folding against N = 2000)
        lam = np.array([r.get("lam_max") or 1.0 for r in labels.values() if (r.get("margin") or 0) < 0])
        if len(lam):
            growth = 2000 * np.log(np.maximum(lam, 1.0))
            res["unstable_orbits_in_family"] = int(len(lam))
            res["unstable_with_linear_growth_below_10_in_2000_periods"] = int(np.sum(growth < math.log(10)))
            res["unstable_with_linear_growth_below_1e3_in_2000_periods"] = int(np.sum(growth < math.log(1e3)))
            res["smallest_lam_max_minus_1_among_unstable"] = float(lam.min() - 1)
        # 3: blocks
        recs = catalog.load("liliao_large", name)
        assert all(r["tier"] == "dev" for r in recs)
        m = np.array([r["masses"] for r in recs], float)
        e1 = np.quantile(m[:, 0] / m[:, 2], [1 / 3, 2 / 3]).tolist()
        e2 = np.quantile(m[:, 1] / m[:, 2], [1 / 2]).tolist()
        res["block_edges_recomputed"] = {"m1": e1, "m2": e2}
        res["block_edges_match"] = bool(np.allclose(e1, sample["block_edges"]["m1"]) and np.allclose(e2, sample["block_edges"]["m2"]))
        res["m3_values_in_family"] = sorted(set(m[:, 2].tolist()))[:5]
        res["n_records"], res["labels_cover_family"] = len(recs), set(labels) == {r["id"] for r in recs}
        res["relative_rotation_min_max"] = [float(min(r["relative_rotation"] for r in recs)), float(max(r["relative_rotation"] for r in recs))]
        # 4: neighbour runs
        runs = V.read_jsonl(d / "neighbours.jsonl")
        ids = [r["id"] for r in runs]
        per = collections.Counter(r["orbit"] for r in runs)
        sampled = {s["id"] for s in sample["sample"]}
        res["runs"] = {"n": len(runs), "duplicate_ids": len(ids) - len(set(ids)),
                       "orbits_with_runs": len(per), "runs_per_orbit": sorted(set(per.values())),
                       "orbits_not_in_sample": sorted(set(per) - sampled), "sampled_without_runs": sorted(sampled - set(per)),
                       "status": dict(collections.Counter(r["status"] for r in runs)),
                       "tol": sorted({r.get("tol") for r in runs}), "prec": sorted({r.get("prec") for r in runs}),
                       "norm_rel_err_max": float(max(abs(r["norm"] / r["rho"] - 1) for r in runs if "norm" in r)),
                       "level_residual_max": float(max(r["level_residual"] for r in runs if "level_residual" in r)),
                       "horizons": sorted({tuple(sorted(r["horizons"])) for r in runs})}
        prep = V.read_jsonl(d / "prep.jsonl")
        res["prep"] = {"n": len(prep), "status": dict(collections.Counter(r["status"] for r in prep)),
                       "ids_match_sample": {r["id"] for r in prep} == sampled}
        # 5: order of events
        stages = V.read_jsonl(d / "stages.jsonl")
        res["stages"] = [{"stage": s["stage"], "started": s["started"], "wall_seconds": round(s["wall_seconds"], 1)} for s in stages]
        mt = {f: time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(d / f)))
              for f in ("labels.jsonl", "sample.json", "prep.jsonl", "neighbours.jsonl", "orbits.jsonl", "config_used.json")}
        res["file_times"] = mt
        first_nb = next(s["started"] for s in stages if s["stage"] == "neighbours")
        res["sample_and_prep_written_before_neighbours_started"] = bool(
            mt["sample.json"] <= first_nb[-8:] and mt["prep.jsonl"] <= first_nb[-8:])
        res["stage_runs_logged"] = dict(collections.Counter(s["stage"] for s in stages))
        # 6: checksums
        res["config_sha256_used"] = used["config_sha256"]
        res["config_unchanged"] = used["config_sha256"] == out["config_sha256_now"]
        now = {"run_regular_test.py": sha(PILOT_EXP / "run_regular_test.py"), "pilot_lib.py": sha(PILOT_EXP / "pilot_lib.py"),
               **{f"rfi/{mod}.py": sha(ROOT / "src" / "rfi" / f"{mod}.py") for mod in (
                   "labels", "neighbourhood", "normal_form", "continuation", "catalog", "jobs", "dynamics", "stability")}}
        res["code_changed_since_run"] = sorted(k for k, v in now.items() if used["code_sha256"].get(k) != v)
        res["code_changed_during_run_recorded"] = used.get("code_changed_during_run")
        out[name] = res
    V.write_json(OUT / "sample_check.json", out)
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
