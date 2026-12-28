"""Experiment 114, step 1b: build and store the test list of the family hier114 (or, with the
environment variable RFI114_FAMILY=pro, of the fallback family hpro114).

DEVELOPMENT PHASE, BLIND. For every one of the N_TEST candidates of unseen_family.test_params()
only the ORBIT is built: Newton refinement of the two-circle guess, the identity check and the
closure over the full relative period. No stability quantity, no twist, no neighbour and no
prediction is computed on a test candidate, here or anywhere in experiment 114.

Run from the campaign folder (one process; run time in README.md section 10):
    .env/bin/python -B experiments/114_unseen_family/u01_lists.py
Writes results/114_unseen_family/test_list_records.json (the stored copy that
unseen_family.test_list() reads; no time stamp, so a second run on the same machine gives the
same bytes) and lists_summary.json, and prints the SHA-256 that belongs in
unseen_family.SNAPSHOT_SHA256.
"""
from __future__ import annotations

import collections
import json
import pathlib
import sys
import time

sys.dont_write_bytecode = True

import numpy as np  # noqa: E402

import os  # noqa: E402

if os.environ.get("RFI114_FAMILY", "retro") == "pro":
    import unseen_family_pro as uf  # noqa: E402
else:
    import unseen_family as uf  # noqa: E402

BANNER = f"DEVELOPMENT PHASE (experiment 114, BLIND rehearsal of the family {uf.SOURCE}): orbits only, nothing computed on them."


def q(vals, ps=(0, 50, 95, 100)):
    v = np.asarray(list(vals), dtype=float)
    return {"n": int(len(v)), **{"p%d" % p: float(np.percentile(v, p)) for p in ps}} if len(v) else None


def main():
    import hashlib
    print(BANNER, flush=True)
    t0 = time.time()
    recs, rejected = uf.test_list(with_rejected=True, recompute=True)
    wall = time.time() - t0
    cand = uf.test_candidates()
    snap = {"status": BANNER, "source": uf.SOURCE, "family": uf.FAMILY, "seed": uf.SEED, "region": uf.REGION,
            "n_candidates": len(cand), "params_sha256": uf.params_sha256(),
            "generator": "experiments/114_unseen_family/" + pathlib.Path(uf.__file__).name,
            "records": recs,
            "rejected": [{"id": rid, "info": info} for rid, info in rejected]}
    uf.SNAPSHOT.parent.mkdir(parents=True, exist_ok=True)
    uf.SNAPSHOT.write_text(json.dumps(snap, indent=None, separators=(",", ":"), sort_keys=True) + "\n")
    sha = hashlib.sha256(uf.SNAPSHOT.read_bytes()).hexdigest()
    ref = [r["given"]["refinement"] for r in recs]
    pp = uf.pilot_params()
    summary = {
        "status": BANNER, "seed": uf.SEED, "region": uf.REGION, "n_candidates": len(cand),
        "accepted": len(recs), "rejected": len(rejected),
        "rejected_reasons": dict(collections.Counter(
            "newton not converged" if not info.get("converged") else "identity check" for _, info in rejected)),
        "params_sha256": uf.params_sha256(), "snapshot_file": str(uf.SNAPSHOT.relative_to(uf._ROOT)),
        "snapshot_sha256": sha, "snapshot_matches_module_constant": sha == uf.SNAPSHOT_SHA256,
        "closure_full_period": q(x["closure_full_period"] for x in ref),
        "newton_residual_half_period": q(x["residual"] for x in ref),
        "newton_iters": dict(sorted(collections.Counter(x["iters"] for x in ref).items())),
        "route": dict(collections.Counter(x.get("route", "direct") for x in ref)),
        "min_outer_over_inner_distance": q(x["identity"]["min_outer_over_inner_distance"] for x in ref),
        "turn_error_max": float(max(max(x["identity"]["inner_turn_error"], x["identity"]["outer_turn_error"]) for x in ref)),
        "relative_period": q(r["period"] for r in recs),
        "rotation_angle_theta": q(r["relative_rotation"] for r in recs),
        "mass_share_largest": q(max(r["masses"]) / sum(r["masses"]) for r in recs),
        "mass_share_smallest": q(min(r["masses"]) / sum(r["masses"]) for r in recs),
        "mass_ratio_largest_over_smallest": q(max(r["masses"]) / min(r["masses"]) for r in recs),
        "mass_ratio_nearest_pair": q(min(max(a, b) / min(a, b) for a, b in ((r["masses"][0], r["masses"][1]),
                                                                              (r["masses"][1], r["masses"][2]),
                                                                              (r["masses"][0], r["masses"][2]))) for r in recs),
        "pilot_members": [{"id": uf.PREFIX + "-P%d" % j, "pool_draw": i, "q_in": a, "q_out": b, "X": c} for j, (i, a, b, c) in enumerate(pp)],
        "smallest_distance_test_candidate_to_pilot_unit_box": uf.check_disjoint().get("pilot"),
        "seconds_to_build": wall,
    }
    (uf.SNAPSHOT.parent / "lists_summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print("candidates %d, accepted %d, rejected %d %s" % (len(cand), len(recs), len(rejected), summary["rejected_reasons"]))
    print("closure over the full relative period:", summary["closure_full_period"])
    print("SHA-256 of test_params():", summary["params_sha256"])
    print("SHA-256 of the stored copy :", sha, "(module constant matches: %s)" % summary["snapshot_matches_module_constant"])
    print("seconds", round(wall))


if __name__ == "__main__":
    main()
