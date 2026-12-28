"""Experiment 116, step 1: the DEVELOPMENT list of the retrograde hierarchical family hier114.

DEVELOPMENT PHASE. Draws of members of hier114 over the parameter box unseen_family.REGION are
walked in the order of one seeded block (seed 20270102). Each draw is built by the generator of
experiment 114, labelled with the frozen labeller and prepared with the frozen preparation
(l_lib.prepare of experiment 111, the full preparation with the twist). Kept: the first 48
linearly stable draws that meet the scope condition of round 3, every linearly stable draw met on
the way that does not meet it (measured and reported apart), and the linearly unstable draws met
on the way (at most 8). The walk stops at the 48th in-scope draw. If fewer than 6 linearly
unstable draws were met, a second, separately flagged draw (seed 20270103, the nominal period
ratio X uniform in log X over [1.05, 1.25], mass ratios as in the region) is walked and only its
linearly unstable members are kept, until 6 are kept in all or 150 such draws have been examined.
The 6 pilot orbits of experiment 114 are added (development data; their stored neighbour runs
are reused). Every draw that was examined is "seen" and is written to the exclusion list, kept
or not.

Before anything is computed: no draw may have the parameters of a member of
unseen_family.test_params() (parameters only are compared; test_list() is never called).

Run from the campaign folder (one process, about 1 minute):
    .env/bin/python -B experiments/116_hier_dev/h01_draw.py
Writes results/116_hier_dev/dev_list.json, dev_exclusion_list.json, dev_prep.jsonl.
Refuses to run again once neighbour results exist.
"""
from __future__ import annotations

import json
import time

import h_lib as H
from h_lib import L, np, uf


def examine(rid, a, b, x, cfg):
    """Build, label and prepare one draw. Returns (row for the list, preparation row or None)."""
    H.guard(rid, (a, b, x))
    row = {"id": rid, "q_in": float(a), "q_out": float(b), "X": float(x), "masses": [float(v) for v in uf.masses_from(a, b)],
           "member": False, "verdict": None, "margin": None, "prep_status": None, "twist_status": None, "in_scope": None,
           "K": None, "kept": False, "group": None}
    rec, info = uf.try_record(float(a), float(b), float(x), rid)
    if rec is None:
        row["refinement"] = {k: info.get(k) for k in ("converged", "residual", "error")}
        return row, None
    row["member"] = True
    p = L.prepare(rec, cfg)
    lab = p.get("label_record") or {}
    row.update(verdict=lab.get("verdict"), margin=lab.get("margin"), prep_status=p.get("status"),
               twist_status=(p.get("twist") or {}).get("status"),
               closure_full_period=rec["given"]["refinement"]["closure_full_period"])
    if p.get("status") != "ok":
        return row, None
    K, m = 1, (0, 0)
    tw = p.get("twist") or {}
    if lab.get("verdict") == "stable" and tw.get("status") == "ok":
        pr = L.primitive_of(p)
        K, m = int(pr["prim_mult"]), (int(pr["m_1"]), int(pr["m_2"]))
    sc = L.scope_of(p, K, m)
    p["K"], p["m"], p["scope"] = K, list(m), sc
    row.update(in_scope=bool(sc["in_scope"]), K=K, angles=sc.get("angles"))
    return row, p


def main():
    print(H.BANNER, flush=True)
    if H.read_jsonl(H.OUT / "dev_neighbours.jsonl"):
        raise SystemExit("REFUSED: neighbour results exist; the development list is not drawn again")
    cfg, sha = L.frozen_config()
    t0 = time.time()
    draws, second = H.main_draws(), H.unstable_draws()
    tpar = H.test_params()
    ppar = np.array([p[1:] for p in uf.pilot_params()], dtype=float)
    # ---- disjointness, on parameters only, for both whole blocks and the pilot orbits ----
    ut = H.unit_box(tpar)
    for name, blk in (("main", draws), ("second", second), ("pilot", ppar)):
        exact = (np.abs(blk[:, None, :] - tpar[None, :, :]).max(axis=2) == 0.0).any()
        assert not exact and H.min_distance(H.unit_box(blk), ut) > 0.0, f"a {name} draw coincides with a test candidate"
    d_main = np.sqrt(((H.unit_box(draws)[:, None, :] - ut[None, :, :]) ** 2).sum(axis=2)).min(axis=1)
    d_second = np.sqrt(((H.unit_box(second)[:, None, :] - ut[None, :, :]) ** 2).sum(axis=2)).min(axis=1)
    d_pilot = np.sqrt(((H.unit_box(ppar)[:, None, :] - ut[None, :, :]) ** 2).sum(axis=2)).min(axis=1)

    rows, kept = [], []
    n_in = n_un = n_out = 0
    for i, (a, b, x) in enumerate(draws):
        row, p = examine(H.dev_id(i), a, b, x, cfg)
        row.update(draw=i, origin="main draw, seed %d" % H.SEED_MAIN,
                   distance_unit_box_to_nearest_test_candidate=float(d_main[i]))
        if p is not None:
            if row["verdict"] == "stable" and row["in_scope"] and n_in < H.N_STABLE_WANTED:
                row["kept"], row["group"], n_in = True, "in_scope", n_in + 1
            elif row["verdict"] == "stable" and not row["in_scope"]:
                row["kept"], row["group"], n_out = True, "linearly_stable_out_of_scope", n_out + 1
            elif row["verdict"] == "unstable" and n_un < H.N_UNSTABLE_MAX:
                row["kept"], row["group"], n_un = True, "linearly_unstable", n_un + 1
            if row["kept"]:
                p["dev"] = {"draw": i, "origin": "main", "group": row["group"], "q_in": float(a), "q_out": float(b), "X": float(x)}
                kept.append(p)
        rows.append(row)
        if n_in >= H.N_STABLE_WANTED:
            break
    n_main = len(rows)
    n_un_main = n_un
    rows2 = []
    if n_un < H.N_UNSTABLE_WANTED:
        for i, (a, b, x) in enumerate(second):
            row, p = examine(H.dev_id(i, second=True), a, b, x, cfg)
            row.update(draw=i, origin="second draw, seed %d, X in [%g, %g]" % (H.SEED_UNSTABLE, *H.X_UNSTABLE),
                       distance_unit_box_to_nearest_test_candidate=float(d_second[i]))
            if p is not None and row["verdict"] == "unstable":
                row["kept"], row["group"], n_un = True, "linearly_unstable", n_un + 1
                p["dev"] = {"draw": i, "origin": "second", "group": row["group"], "q_in": float(a), "q_out": float(b), "X": float(x)}
                kept.append(p)
            rows2.append(row)
            if n_un >= H.N_UNSTABLE_WANTED:
                break
    # ---- the 6 pilot orbits of experiment 114: prepared again in full, the reference orbit must be the stored one ----
    stored = {p["id"]: p for p in H.read_jsonl(H.OUT114 / "pilot_prep.jsonl")}
    rows_p = []
    for j, ((pool_i, a, b, x), rec) in enumerate(zip(uf.pilot_params(), uf.pilot_list())):
        H.guard(rec["id"], (a, b, x))
        p = L.prepare(rec, cfg)
        if p.get("status") != "ok":
            raise SystemExit(f"preparation failed for {rec['id']}")
        so = stored[rec["id"]]["orb"]
        same = all(p["orb"][k] == so[k] for k in so if k != "cpu_per_period")
        if not same:
            raise SystemExit(f"{rec['id']}: the reference orbit prepared here is not the stored one of experiment 114")
        lab, tw = p["label_record"], p.get("twist") or {}
        K, m = 1, (0, 0)
        if lab.get("verdict") == "stable" and tw.get("status") == "ok":
            pr = L.primitive_of(p)
            K, m = int(pr["prim_mult"]), (int(pr["m_1"]), int(pr["m_2"]))
        sc = L.scope_of(p, K, m)
        p["K"], p["m"], p["scope"] = K, list(m), sc
        grp = "in_scope" if sc["in_scope"] else ("linearly_unstable" if lab.get("verdict") == "unstable" else "linearly_stable_out_of_scope")
        p["dev"] = {"draw": None, "origin": "pilot", "group": grp, "q_in": float(a), "q_out": float(b), "X": float(x),
                    "pool_draw_of_experiment_114": pool_i}
        kept.append(p)
        rows_p.append({"id": rec["id"], "q_in": float(a), "q_out": float(b), "X": float(x), "masses": [float(v) for v in rec["masses"]],
                       "member": True, "verdict": lab.get("verdict"), "margin": lab.get("margin"), "prep_status": "ok",
                       "twist_status": tw.get("status"), "in_scope": bool(sc["in_scope"]), "K": K, "kept": True, "group": grp,
                       "origin": "pilot of experiment 114", "reference_orbit_equals_stored_114": True,
                       "distance_unit_box_to_nearest_test_candidate": float(d_pilot[j])})
    H.OUT.mkdir(parents=True, exist_ok=True)
    with (H.OUT / "dev_prep.jsonl").open("w") as fh:
        for p in kept:
            fh.write(json.dumps(H.nf.jsonable(p), default=str) + "\n")
    allrows = rows + rows2 + rows_p
    ex_main, ex_second = np.arange(n_main), np.arange(len(rows2))
    kept_idx_main = np.array([r["draw"] for r in rows if r["kept"]], dtype=int)
    kept_idx_second = np.array([r["draw"] for r in rows2 if r["kept"]], dtype=int)
    dmin = {
        "examined_main_draws_to_test_candidates": float(d_main[ex_main].min()),
        "kept_main_draws_to_test_candidates": float(d_main[kept_idx_main].min()),
        "examined_second_draws_to_test_candidates": float(d_second[ex_second].min()) if len(rows2) else None,
        "kept_second_draws_to_test_candidates": float(d_second[kept_idx_second].min()) if len(kept_idx_second) else None,
        "pilot_orbits_to_test_candidates": float(d_pilot.min()),
        "whole_main_block_of_%d_to_test_candidates" % len(draws): float(d_main.min()),
        "whole_second_block_of_%d_to_test_candidates" % len(second): float(d_second.min())}
    dmin["every_development_orbit_examined_or_kept"] = float(min(v for k, v in dmin.items() if v is not None and not k.startswith("whole")))

    def cnt(rs, **kw):
        return int(sum(all(r.get(k) == v for k, v in kw.items()) for r in rs))

    summary = {
        "status": H.BANNER, "family": uf.FAMILY, "region": uf.REGION, "seed_main": H.SEED_MAIN, "seed_second": H.SEED_UNSTABLE,
        "X_range_of_the_second_draw": list(H.X_UNSTABLE), "rule": " ".join(__doc__.split("\n\n")[1].split()),
        "frozen_config_sha256": sha, "imported_files_sha256": H.imported_files_sha(),
        "main_draw": {"examined": n_main, "not_a_member": cnt(rows, member=False), "linearly_stable": cnt(rows, verdict="stable"),
                      "linearly_stable_in_scope": cnt(rows, verdict="stable", in_scope=True),
                      "linearly_stable_out_of_scope": cnt(rows, verdict="stable", in_scope=False),
                      "linearly_unstable": cnt(rows, verdict="unstable"),
                      "other_verdict_or_failed": int(sum(r["member"] and r["verdict"] not in ("stable", "unstable") for r in rows)),
                      "kept_in_scope": n_in, "kept_out_of_scope_linearly_stable": n_out, "kept_linearly_unstable": n_un_main},
        "second_draw": {"used": bool(rows2), "examined": len(rows2), "not_a_member": cnt(rows2, member=False),
                        "linearly_stable_not_kept": cnt(rows2, verdict="stable"), "linearly_unstable_kept": cnt(rows2, kept=True)},
        "pilot": {"orbits": len(rows_p), "linearly_stable_in_scope": cnt(rows_p, group="in_scope"),
                  "linearly_unstable": cnt(rows_p, group="linearly_unstable")},
        "kept_total": len(kept), "kept_linearly_unstable_total_without_pilot": n_un,
        "smallest_distance_in_the_unit_box_q_in_q_out_logX": dmin,
        "exact_coincidence_with_a_test_candidate": False,
        "seconds": time.time() - t0, "draws": allrows}
    H.write_json(H.OUT / "dev_list.json", summary)
    excl = {"status": H.BANNER,
            "purpose": "exclusion list for the frozen pipeline: every member of the retrograde hierarchical family hier114 on "
                       "which experiment 116 computed anything (all examined draws of the seeds 20270102 and 20270103, kept or "
                       "not) and the 6 pilot orbits of experiment 114. A test orbit must not have the parameters of any entry.",
            "columns": ["id", "q_in", "q_out", "X", "m1", "m2", "m3", "origin", "kept_for_neighbour_runs"],
            "orbits": [[r["id"], r["q_in"], r["q_out"], r["X"], *r["masses"],
                        ("development draw of experiment 116, seed %d" % H.SEED_MAIN) if r["origin"].startswith("main") else
                        ("development draw of experiment 116, second draw, seed %d, X in [%g, %g]" % (H.SEED_UNSTABLE, *H.X_UNSTABLE))
                        if r["origin"].startswith("second") else "pilot of experiment 114", bool(r["kept"])] for r in allrows]}
    H.write_json(H.OUT / "dev_exclusion_list.json", excl)
    md = summary["main_draw"]
    print("main draw: examined %d: %d linearly stable (%d in scope, %d out of scope), %d linearly unstable, %d not a member; "
          "kept %d + %d + %d" % (n_main, md["linearly_stable"], md["linearly_stable_in_scope"], md["linearly_stable_out_of_scope"],
                                 md["linearly_unstable"], md["not_a_member"], n_in, n_out, n_un_main))
    print("second draw (X in [%g, %g]): examined %d, linearly unstable kept %d" % (*H.X_UNSTABLE, len(rows2), cnt(rows2, kept=True)))
    print("pilot orbits of experiment 114 added: %d (reference orbits equal to the stored ones)" % len(rows_p))
    print("smallest distance in the unit box to a test candidate: examined main draws %.4g, examined second draws %s, pilot %.4g" % (
        dmin["examined_main_draws_to_test_candidates"],
        "-" if dmin["examined_second_draws_to_test_candidates"] is None else "%.4g" % dmin["examined_second_draws_to_test_candidates"],
        dmin["pilot_orbits_to_test_candidates"]))
    print("kept orbits: %d; seconds %.0f" % (len(kept), time.time() - t0))


if __name__ == "__main__":
    main()
