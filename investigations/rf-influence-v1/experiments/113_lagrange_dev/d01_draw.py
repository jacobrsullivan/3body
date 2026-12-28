"""Experiment 113, step 1: the Lagrange DEVELOPMENT list (seed 20261231).

DEVELOPMENT PHASE. Draws of elliptic Lagrange orbits over the parameter box of
lagrange_family.REGION are walked in the order of one seeded block. Each draw is labelled with
the frozen labeller and prepared with the frozen preparation (l_lib.prepare of experiment 111).
Kept: the first 48 linearly stable draws and the first 8 linearly unstable ones; the walk stops
when the 48th linearly stable draw is found. Every draw that was examined is "seen" and is
written to the exclusion list, kept or not.

Before anything is computed: no draw may have the parameters of a member of
lagrange_family.test_params() or pilot_params() (parameters only are compared).

Run from the campaign folder (one process, about 15 seconds):
    .env/bin/python -B experiments/113_lagrange_dev/d01_draw.py
Writes results/113_lagrange_dev/dev_list.json, dev_exclusion_list.json, dev_prep.jsonl.
Refuses to run again once neighbour results exist.
"""
from __future__ import annotations

import json
import time

import d_lib as D
from d_lib import L, lf, np


def main():
    print(D.BANNER, flush=True)
    if D.read_jsonl(D.OUT / "dev_neighbours.jsonl"):
        raise SystemExit("REFUSED: neighbour results exist; the development list is not drawn again")
    cfg, sha = L.frozen_config()
    draws = D.dev_draws()
    tpar, ppar = D.reserved_params()
    # ---- disjointness, on parameters only, for the whole block ----
    v_dev, v_test, v_pilot = D.m_e_vector(draws), D.m_e_vector(tpar), D.m_e_vector(ppar)
    d_test = np.sqrt(((v_dev[:, None, :] - v_test[None, :, :]) ** 2).sum(axis=2))
    d_pilot = np.sqrt(((v_dev[:, None, :] - v_pilot[None, :, :]) ** 2).sum(axis=2))
    assert d_test.min() > 0.0 and d_pilot.min() > 0.0, "a development draw coincides with a reserved orbit"
    box_test = np.sqrt(((lf._scaled(draws)[:, None, :] - lf._scaled(tpar)[None, :, :]) ** 2).sum(axis=2))
    box_pilot = np.sqrt(((lf._scaled(draws)[:, None, :] - lf._scaled(ppar)[None, :, :]) ** 2).sum(axis=2))
    t0 = time.time()
    rows, kept_prep, n_st, n_un = [], [], 0, 0
    for i, (b, q, e) in enumerate(draws):
        rid = D.dev_id(i)
        D.guard_not_reserved(rid, (b, q, e))
        rec = lf.record(float(b), float(q), float(e), rid=rid)
        p = L.prepare(rec, cfg)
        lab = p.get("label_record") or {}
        verdict = lab.get("verdict")
        keep = False
        if p.get("status") == "ok" and verdict == "stable" and n_st < D.N_STABLE_WANTED:
            keep, n_st = True, n_st + 1
        elif p.get("status") == "ok" and verdict == "unstable" and n_un < D.N_UNSTABLE_MAX:
            keep, n_un = True, n_un + 1
        rows.append({"draw": i, "id": rid, "beta": float(b), "q": float(q), "e": float(e),
                     "masses": [float(x) for x in rec["masses"]], "verdict": verdict, "margin": lab.get("margin"),
                     "prep_status": p.get("status"), "twist_status": (p.get("twist") or {}).get("status"), "kept": keep,
                     "distance_m_e_to_nearest_test_candidate": float(d_test[i].min()),
                     "distance_m_e_to_nearest_pilot_orbit": float(d_pilot[i].min()),
                     "distance_unit_box_to_nearest_test_candidate": float(box_test[i].min())})
        if keep:
            p["dev"] = {"draw": i, "beta": float(b), "q": float(q), "e": float(e)}
            kept_prep.append(p)
        if n_st >= D.N_STABLE_WANTED:
            break
    n_seen = len(rows)
    D.OUT.mkdir(parents=True, exist_ok=True)
    with (D.OUT / "dev_prep.jsonl").open("w") as fh:
        for p in kept_prep:
            fh.write(json.dumps(D.nf.jsonable(p), default=str) + "\n")
    seen = np.arange(n_seen)
    kept = np.array([r["draw"] for r in rows if r["kept"]])
    summary = {
        "status": D.BANNER, "seed": D.SEED, "region": lf.REGION, "rule": __doc__.split("\n\n")[1].replace("\n", " "),
        "frozen_config_sha256": sha, "imported_files_sha256": D.imported_files_sha(),
        "n_draws_examined": n_seen, "n_linearly_stable_examined": int(sum(r["verdict"] == "stable" for r in rows)),
        "n_linearly_unstable_examined": int(sum(r["verdict"] == "unstable" for r in rows)),
        "n_other_verdict_or_failed": int(sum(r["verdict"] not in ("stable", "unstable") for r in rows)),
        "n_kept_linearly_stable": n_st, "n_kept_linearly_unstable": n_un,
        "smallest_distance_in_m1_m2_m3_e": {
            "examined_draws_to_test_candidates": float(d_test[seen].min()),
            "kept_draws_to_test_candidates": float(d_test[kept].min()),
            "examined_draws_to_pilot_orbits": float(d_pilot[seen].min()),
            "kept_draws_to_pilot_orbits": float(d_pilot[kept].min()),
            "whole_block_of_%d_to_test_candidates" % len(draws): float(d_test.min()),
            "whole_block_of_%d_to_pilot_orbits" % len(draws): float(d_pilot.min())},
        "smallest_distance_in_unit_box_beta_log10q_e": {
            "examined_draws_to_test_candidates": float(box_test[seen].min()),
            "kept_draws_to_test_candidates": float(box_test[kept].min()),
            "examined_draws_to_pilot_orbits": float(box_pilot[seen].min())},
        "seconds": time.time() - t0, "draws": rows}
    D.write_json(D.OUT / "dev_list.json", summary)
    pil = [{"id": "lag111-P%d" % j, "beta": b, "q": q, "e": e, "masses": list(lf.masses_from(b, q)), "origin": "pilot of experiment 111"}
           for j, (_, b, q, e) in enumerate(lf.pilot_params())]
    excl = {"status": D.BANNER,
            "purpose": "exclusion list for the frozen pipeline: every elliptic Lagrange orbit on which experiment 113 "
                       "computed anything (all examined draws of seed 20261231, kept or not) and the 8 pilot orbits of "
                       "experiment 111. A test orbit must not have the parameters of any entry.",
            "columns": ["id", "beta", "q", "e", "m1", "m2", "m3", "origin", "kept_for_neighbour_runs"],
            "orbits": [[r["id"], r["beta"], r["q"], r["e"], *r["masses"], "development draw of experiment 113, seed 20261231", r["kept"]]
                       for r in rows]
                      + [[p["id"], p["beta"], p["q"], p["e"], *p["masses"], p["origin"], True] for p in pil]}
    D.write_json(D.OUT / "dev_exclusion_list.json", excl)
    print("draws examined %d: %d linearly stable, %d linearly unstable, %d other; kept %d + %d; %.0f s" % (
        n_seen, summary["n_linearly_stable_examined"], summary["n_linearly_unstable_examined"],
        summary["n_other_verdict_or_failed"], n_st, n_un, time.time() - t0))
    print("smallest distance in (m1, m2, m3, e): examined draws to a test candidate %.3e, to a pilot orbit %.3e" % (
        d_test[seen].min(), d_pilot[seen].min()))
    print("twist status of the kept linearly stable draws:",
          sorted(set((p.get("twist") or {}).get("status") for p in kept_prep if D.is_stable(p))))


if __name__ == "__main__":
    main()
