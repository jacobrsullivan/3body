"""Experiment 071, check (2) CORRECTNESS: re-measure 10 pilot orbits.

    .env/bin/python experiments/071_regular_pilot_verify/03_recompute_orbits.py

Orbits: one per margin stratum of roadmap_case2 (9) and one of roadmap_case1, picked from the
pilot's sample by a generator seeded with (VERIFY_SEED, "pick10"). Nothing about the pilot's
outcomes enters the choice.

For each orbit:
  margins   labeller A (rfi.labels.label_record, rung 0) and labeller B (rfi_b.labeller, rung 0),
            each on (i) the catalogue record loaded through rfi.catalog and (ii) the pilot's
            refined working state (prep.jsonl, key "work").
  O3        rfi.neighbourhood at rho = 1e-4 and 1e-3 (ladder indices 0 and 2), 48 neighbours,
            base seed NEW_BASE_SEED (the pilot used 20261224), N = 2000, horizons 1000 and 2000,
            every other run parameter as in the pilot's config. Three variants:
              R  pilot's refined state, new seed          (sampling noise of the pilot's shares)
              C  catalogue state without refinement, new seed (paired with R: effect of refinement)
              P  pilot's refined state, PILOT seed, k < 4  (exact reproduction of stored runs)
Outputs (results/071_regular_pilot_verify/): recompute_pick.json, recompute_margins.json,
recompute_neighbours.jsonl (resumable: finished neighbours are skipped).
"""
from __future__ import annotations

import json

import v_common as V
from v_common import OUT, PILOT_EXP

import numpy as np  # noqa: E402

RHO_IDX = (0, 2)
N_NEW = 48


def pick():
    rng = V.rng_for("pick10")
    chosen = []
    _, sample2, _ = V.load_family("roadmap_case2")
    by = {}
    for s in sample2["sample"]:
        by.setdefault(s["stratum"], []).append(s)
    for st in ("st1", "st2", "st3", "st4", "un1", "un2", "un3", "un4", "un5"):
        rows = sorted(by[st], key=lambda s: s["draw"])
        chosen.append(("roadmap_case2", rows[int(rng.integers(len(rows)))]))
    _, sample1, _ = V.load_family("roadmap_case1")
    by = {}
    for s in sample1["sample"]:
        by.setdefault(s["stratum"], []).append(s)
    st = sorted(by)[int(rng.integers(len(by)))]
    rows = sorted(by[st], key=lambda s: s["draw"])
    chosen.append(("roadmap_case1", rows[int(rng.integers(len(rows)))]))
    return chosen


def slim_rec(r):
    out = {k: r.get(k) for k in ("id", "dim", "masses", "q0", "v0", "period", "relative_rotation")}
    out["relative_rotation"] = float(out.get("relative_rotation") or 0.0)
    return out


def main():
    from rfi import catalog, jobs, labels
    from rfi import neighbourhood as nb
    from rfi_b import labeller as lb

    cfg = json.loads((PILOT_EXP / "config_pilot.json").read_text())
    run_cfg = dict(cfg["o3"]["run"])
    chosen = pick()
    V.write_json(OUT / "recompute_pick.json", [{"family": f, **s} for f, s in chosen])
    cat = {}
    for fam in ("roadmap_case2", "roadmap_case1"):
        want = {s["id"] for f, s in chosen if f == fam}
        for r in catalog.load("liliao_large", fam):
            if r["id"] in want:
                assert r["tier"] == "dev"
                cat[r["id"]] = slim_rec(r)
    margins, todo = [], []
    for fam, s in chosen:
        prep, _, _ = V.load_family(fam)
        p = prep[s["id"]]
        row = {"id": s["id"], "family": fam, "stratum": s["stratum"],
               "pilot_margin_family": s["margin_family"], "pilot_margin_refined": p["label"]["margin"],
               "pilot_margin_err_refined": p["label"]["margin_err"], "pilot_verdict_refined": p["label"]["verdict"]}
        for name, rec in (("catalogue", cat[s["id"]]), ("refined", p["work"])):
            a = labels.label_record(rec, max_rung=0, tol_pair=(1e-15, 1e-18))
            b = lb.label_record(rec, max_rung=0, keep_runs=False)
            row[f"A_{name}"] = {k: a.get(k) for k in ("verdict", "margin", "margin_err", "closure")}
            row[f"B_{name}"] = {k: b.get(k) for k in ("verdict", "margin", "margin_err", "closure_cart", "rho")}
        margins.append(row)
        orb_r = nb.prepare_orbit(p["work"], tol=run_cfg["tol"])
        orb_c = nb.prepare_orbit(cat[s["id"]], tol=run_cfg["tol"])
        row["scales"] = {"pilot": {k: p["orb"][k] for k in ("ell", "u", "d_min", "r_max", "samples_per_period")},
                         "R": {k: orb_r[k] for k in ("ell", "u", "d_min", "r_max", "samples_per_period", "closure")},
                         "C": {k: orb_c[k] for k in ("ell", "u", "d_min", "r_max", "samples_per_period", "closure")}}
        new = dict(run_cfg, base_seed=V.NEW_BASE_SEED)
        for tag, orb, c, n in (("R", orb_r, new, N_NEW), ("C", orb_c, new, N_NEW), ("P", orb_r, run_cfg, 4)):
            js = nb.make_jobs(orb, cfg["o3"]["rho_ladder"], n, c, tag=tag)
            todo += [dict(j, variant=tag) for j in js if j["rho_index"] in RHO_IDX]
    V.write_json(OUT / "recompute_margins.json", margins)
    print(f"{len(todo)} neighbour runs", flush=True)
    info = jobs.run(V.neighbour_job, todo, OUT / "recompute_neighbours.jsonl", workers=V.WORKERS, log_every=200)
    print(info)


if __name__ == "__main__":
    main()
