"""Experiment 090, step (a): build the orbit list of one replication set, exactly as
notes/06_amendment_1_replication_plan.md specifies, with scores S0..S5 computed BEFORE any
neighbour is run.

    nice -n 10 .env/bin/python experiments/090_replication/prepare_sets.py R3
    nice -n 10 .env/bin/python experiments/090_replication/prepare_sets.py R2
    nice -n 10 .env/bin/python experiments/090_replication/prepare_sets.py R1 --sealed-run-finished

Options: --config (default config_replication.json of this folder), --out-root (default: the
config's out_root), --workers (1 to 4, default: the config's).

R3  liliao_large/roadmap_case1 through rfi.catalog. Sorted ids, shuffled with
    numpy.random.default_rng(20261225).permutation; the shuffled list is walked; for each orbit
    labeller A at rung 0 (frozen worker label_work) and then the frozen worker prep_work of
    experiment 080 (closure, refinement to closure below 1e-12 with rfi.continuation, label of
    the state used, twist with the frozen thresholds, scores, orbit scales); the set is the first
    48 orbits of the walk whose twist status is "ok". The catalogue record is used as given
    (period = three traversals of a shorter orbit, rotation 0.383 rad), as in the pilot.
R2  hristov/stab971 (validation tier; the use is a row of results/registry.csv). Records of
    results/061_twist_stab971/stab971.jsonl with label verdict "stable" whose stored twist has
    status "ok" after rfi.normal_form.apply_thresholds with the frozen thresholds; of those the 40
    with the smallest given.T_star (ties by id). Scores from the stored twist data. Reference
    state: the catalogue state in double precision (see replication_lib.r2_prep_work).
R1  the post-freeze orbit file written by experiments/080_lockbox/postfreeze.py. Orbits whose
    stored label (labeller A, rung 0) has verdict "stable"; sorted ids, the same seeded walk as
    R3, twist and scores by prep_work; the first 48 with twist status "ok". The file lives in the
    folder of the sealed run, so R1 is refused unless --sealed-run-finished is given (the
    coordinator's statement that the run has ended). Not run by the agent that wrote this folder.

Amendment 3 (notes/08_amendment_3_replication_extension.md; config_amendment3.json, which is the
default config for these two sets):

    nice -n 5 .env/bin/python experiments/090_replication/prepare_sets.py R4
    nice -n 5 .env/bin/python experiments/090_replication/prepare_sets.py R2b

R2b hristov/stab971 (validation tier; its own row of results/registry.csv). The same 160 stored
    records as R2's eligible list, reduced to distinct orbits with data/derived/orbit_index.parquet
    (columns record_id, orbit_id): the first record by id of each orbit_id. Scores from the
    stored twist data, before any neighbour run. Reference state: the catalogue state in double
    precision, never refined; its closure after one period is recorded, and an orbit whose
    closure exceeds 1e-6 is listed as "not followable in double precision" and left out of the
    set. Order of the set: increasing T* (ties by id). Horizon N = max(300, round(9238 / T*)).
R4  liliao_large/roadmap_case2 through rfi.catalog (development tier). Candidates: orbits with
    verdict "stable" in results/labels_rung0/liliao_large__roadmap_case2.jsonl (labeller A, rung
    0) that are in neither sample.json of the pilot (experiment 070) nor of the smoke test
    (experiment 080). Sorted ids, shuffled with numpy.random.default_rng(20261226), walked with
    the same code as R3 (frozen workers label_work and prep_work; the record's own
    relative_rotation is passed on); the set is the first 48 orbits of the walk with twist
    status "ok".

Writes OUT_ROOT/<SET>/: config_used.json, labels.jsonl (R3, R4), prep.jsonl, set.json (the orbit
list in order, with scores, horizons and every count of the selection), cost_estimate.json,
stages.jsonl. Resumable: finished jobs are skipped; set.json is rebuilt from the job files.
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import pathlib
import sys
import time

sys.dont_write_bytecode = True      # no bytecode cache beside this folder's or the frozen files
import replication_lib as rl  # noqa: E402
from replication_lib import ROOT, pl, rrt, nf, jobs, catalog

SCRIPT = "prepare_sets.py"


def _score_row(p, s0_source="prep label (labeller A, rung 0, state used)", scores=None):
    lab = p.get("label") or {}
    orb = p.get("orb") or {}
    ref = p.get("refine") or {}
    return {"id": p["id"], "masses": p.get("masses"), "scores": dict(scores if scores is not None else p["scores"]),
            "S0_source": s0_source, "verdict": lab.get("verdict"), "margin": lab.get("margin"),
            "margin_err": lab.get("margin_err"), "twist_status": (p.get("twist") or {}).get("status"),
            "closure_catalogue": ref.get("closure_catalogue"), "closure_used": ref.get("closure_used"),
            "refine_attempted": ref.get("attempted"), "refine_accepted": ref.get("accepted"),
            "refine_method": ref.get("method"), "period": orb.get("period"),
            "relative_rotation": orb.get("relative_rotation"), "T_star_scale_free": orb.get("scale_free_period"),
            "steps_per_period": orb.get("steps_per_period"), "samples_per_period": orb.get("samples_per_period"),
            "d_min_over_r_max": (orb["d_min"] / orb["r_max"]) if orb else None}


def add_orbit_identity(res):
    """Descriptive, changes no selection: the orbit identity of each selected record from the
    campaign's canonical index (data/derived/orbit_index.parquet, experiment 012, built without
    stability information), and the groups of selected records that are one orbit listed more
    than once (for example two starting states). For such groups the scores are compared."""
    f = ROOT / "data" / "derived" / "orbit_index.parquet"
    chk = res.setdefault("checks", {})
    try:
        import pandas as pd
        ids = [s["id"] for s in res["selected"]]
        d = pd.read_parquet(f, columns=["record_id", "orbit_id"], filters=[("record_id", "in", ids)])
        m = dict(zip(d["record_id"], d["orbit_id"]))
    except Exception as exc:  # noqa: BLE001
        chk["orbit_identity"] = {"available": False, "error": repr(exc)[:200]}
        return
    groups = collections.defaultdict(list)
    for s in res["selected"]:
        s["orbit_id_index"] = m.get(s["id"])
        groups[s["orbit_id_index"] or s["id"]].append(s)
    multi = []
    for oid, g in groups.items():
        if len(g) < 2:
            continue
        row = {"orbit_id": oid, "records": [s["id"] for s in g]}
        for k in ("S0_margin", "S1_resdist", "S2_twist_reach", "S3_nf_radius", "S4_combined", "S5_twist_cond"):
            v = [s["scores"].get(k) for s in g]
            row[k] = v
            row[k + "_max_over_min"] = (max(v) / min(v)) if all(x is not None and x > 0 for x in v) else None
        multi.append(row)
    chk["orbit_identity"] = {
        "available": True, "index": "data/derived/orbit_index.parquet", "records": len(res["selected"]),
        "records_found_in_index": int(sum(s["orbit_id_index"] is not None for s in res["selected"])),
        "distinct_orbits": len(groups), "orbits_listed_more_than_once": len(multi), "groups": multi,
        "largest_ratio_within_a_group": {k: max((r[k + "_max_over_min"] for r in multi if r[k + "_max_over_min"]), default=None)
                                         for k in ("S0_margin", "S2_twist_reach", "S3_nf_radius", "S4_combined")},
        "groups_with_S4_differing_by_more_than_1_percent": int(sum(
            bool(r["S4_combined_max_over_min"] and r["S4_combined_max_over_min"] > 1.01) for r in multi))}


def _cost(selected, rcfg, out):
    est = rl.cost_estimate([{"id": s["id"], "n_periods": s["n_periods"], "mid": s["mid"],
                             "steps_per_period": s["steps_per_period"], "samples_per_period": s["samples_per_period"]}
                            for s in selected], rcfg)
    pl.write_json(out / "cost_estimate.json", est)
    return est


# ---------------------------------------------------------------------------------------------
# R1 and R3: the seeded walk
# ---------------------------------------------------------------------------------------------
def walk_set(name, sc, rcfg, cfg, out, workers, recs_by_id, eligible_ids, file_label=None, extra=None):
    order = rl.seeded_order(eligible_ids, rcfg["seed"])
    n_want = int(sc["n_orbits"])

    def sbin_of(oid, lab_row):
        row = file_label[oid] if file_label is not None else lab_row
        m = (row or {}).get("margin")
        return int(m is not None and math.isfinite(m) and m > 0)

    lab, prep, info = rl.walk_and_prepare(order, recs_by_id, sbin_of, cfg, out, n_want, sc["pool_initial"],
                                          sc["pool_step"], workers, label_stage=file_label is None)
    n_p, mid = rl.horizon_of(sc)
    walk, selected = [], []
    for wi, oid in enumerate(order[:info["pool_final"]]):
        p = prep.get(oid) or {}
        lrow = (file_label or lab).get(oid) or {}
        ok = rl.twist_ok(p)
        take = ok and len(selected) < n_want
        walk.append({"walk_index": wi, "id": oid, "verdict_record": lrow.get("verdict"), "margin_record": lrow.get("margin"),
                     "prep_status": p.get("status"), "prep_error": p.get("error"),
                     "twist_status": (p.get("twist") or {}).get("status"),
                     "twist_first_pass_status": (p.get("twist") or {}).get("first_pass_status"),
                     "verdict_state_used": (p.get("label") or {}).get("verdict"), "selected": bool(take)})
        if not take:
            continue
        scores, src = dict(p["scores"]), "prep label (labeller A, rung 0, state used)"
        if scores.get("S0_margin") is None or (p.get("label") or {}).get("verdict") == "sealed":
            # rfi.labels refuses ids of a sealed family unless the opening token is set, which this
            # folder never does: S0 is then the margin stored in the post-freeze file (labeller A,
            # rung 0, computed by postfreeze.py inside the authorised run, for the state in that file)
            if file_label is None:
                raise RuntimeError(f"no margin for {oid}")
            scores["S0_margin"] = file_label[oid].get("margin")
            src = "post-freeze orbit file (labeller A, rung 0, catalogue state of that file)"
        row = _score_row(p, src, scores)
        row.update({"walk_index": wi, "n_periods": n_p, "mid": mid, "verdict_record": lrow.get("verdict"),
                    "margin_record": lrow.get("margin")})
        selected.append(row)
    res = {"set": name, "kind": sc["kind"], "text": sc["text"], "seed": rcfg["seed"],
           "procedure": "sorted ids (as strings) -> numpy.random.default_rng(seed).permutation -> walk the shuffled "
                        "list -> keep the first n_orbits whose prep status is ok and whose twist status is ok "
                        "(frozen thresholds); orbits after the last one kept were computed only because the walk "
                        "is done in pools and do not affect the selection",
           "n_eligible": len(order), "n_want": n_want, "n_selected": len(selected), "complete": len(selected) == n_want,
           "pool_final": info["pool_final"],
           "exhausted": bool(len(selected) < n_want and info["pool_final"] >= len(order)),
           "walked_until_index": selected[-1]["walk_index"] if selected else None,
           "counts_in_walk_up_to_last_selected": dict(collections.Counter(
               str(w["twist_status"]) for w in walk if selected and w["walk_index"] <= selected[-1]["walk_index"])),
           "verdicts_selected": dict(collections.Counter(str(s["verdict_record"]) for s in selected)),
           "S0_sources": dict(collections.Counter(s["S0_source"] for s in selected)),
           "refined_selected": int(sum(bool(s["refine_accepted"]) for s in selected)),
           "closure_used_max": max((s["closure_used"] for s in selected), default=None),
           "horizon": {"n_periods": n_p, "mid": mid}, "walk": walk, "selected": selected, "checks": extra or {}}
    return res, info


def checks_r3(selected_ids):
    """Two descriptive checks of the R3 list (they change nothing): (1) pairs that are the same
    physical orbit listed twice under (m1, m2, 1) <-> (m1/m2, 1/m2, 1) (experiment 012);
    (2) orbits that the pilot (experiment 070) sampled with its five-rung ladder."""
    out = {}
    def key(m1, m2):
        return f"liliao_large:roadmap_case1:{m1:.4f}_{m2:.4f}"
    sel = set(selected_ids)
    pairs = []
    for oid in selected_ids:
        m1, m2 = (float(x) for x in oid.rsplit(":", 1)[1].split("_"))
        partner = key(m1 / m2, 1.0 / m2)
        if partner in sel and partner != oid and partner > oid:
            pairs.append([oid, partner])
    out["mass_relabelling_pairs_in_set"] = pairs
    f = ROOT / "results" / "070_regular_pilot" / "liliao_large__roadmap_case1" / "sample.json"
    if f.exists():
        pilot = {s["id"] for s in json.loads(f.read_text())["sample"]}
        out["also_sampled_by_pilot_070"] = sorted(sel & pilot)
        out["pilot_sample_size"] = len(pilot)
    else:
        out["also_sampled_by_pilot_070"] = None
    return out


def prepare_r3(sc, rcfg, cfg, out, workers):
    if catalog.tier(sc["source"], sc["subset"]) != "dev":
        sys.exit("REFUSED: R3 must be a development-tier subset")
    recs = {r["id"]: r for r in catalog.load(sc["source"], sc["subset"])}
    res, info = walk_set("R3", sc, rcfg, cfg, out, workers, recs, list(recs))
    res.update({"source": sc["source"], "subset": sc["subset"], "tier": "dev", "n_records": len(recs)})
    res["checks"] = checks_r3([s["id"] for s in res["selected"]])
    add_orbit_identity(res)
    return res, info


def prepare_r1(sc, rcfg, cfg, out, workers, a):
    f = pathlib.Path(a.orbit_file).resolve() if a.orbit_file else (ROOT / sc["orbit_file"]).resolve()
    inside_sealed = rl.SEALED_RUN_DIR.resolve() in f.parents
    if inside_sealed and not a.sealed_run_finished:
        sys.exit(f"REFUSED before opening anything: {f} is inside the folder of the sealed run. Start R1 with "
                 "--sealed-run-finished only after the coordinator has said that the run has ended.")
    if not f.exists():
        sys.exit(f"{f} not found")
    rows = pl.read_jsonl(f)
    by = {r["id"]: r for r in rows}
    if len(by) != len(rows):
        sys.exit("REFUSED: ids of the post-freeze file are not unique")
    bad = [r["id"] for r in rows if r.get("tier") != "post-freeze" or int(r.get("dim", 0)) != 2]
    if bad:
        sys.exit(f"REFUSED: {len(bad)} records of {f} are not planar post-freeze records")
    file_label = {i: (r.get("label") or {}) for i, r in by.items()}
    eligible = [i for i, lab in file_label.items() if lab.get("verdict") == "stable"]
    extra = {"orbit_file": str(f), "orbit_file_sha256": pl.sha256(f), "inside_sealed_run_folder": bool(inside_sealed),
             "records_in_file": len(rows),
             "verdicts_in_file": dict(collections.Counter(str(lab.get("verdict")) for lab in file_label.values()))}
    res, info = walk_set("R1", sc, rcfg, cfg, out, workers, by, eligible, file_label=file_label, extra=extra)
    sel = {s["id"] for s in res["selected"]}
    res["checks"]["selected_with_other_fingerprint_than_seed"] = sorted(i for i in sel if by[i].get("same_fingerprint") is False)
    res["checks"]["selected_closure_full_period_max"] = max((by[i].get("closure_full_period") or 0.0 for i in sel), default=None)
    res["checks"]["verdict_state_used_differs_from_file"] = sorted(
        w["id"] for w in res["walk"] if w["selected"] and w["verdict_state_used"] not in ("stable", "sealed"))
    res["tier"] = "post-freeze"
    return res, info


# ---------------------------------------------------------------------------------------------
# R2
# ---------------------------------------------------------------------------------------------
def prepare_r2(sc, rcfg, cfg, out, workers):
    if catalog.tier(sc["source"], sc["subset"]) != "validation":
        sys.exit("REFUSED: R2 is defined on the validation-tier subset hristov/stab971")
    reg = (ROOT / "results" / "registry.csv").read_text()
    if "090_replication" not in reg:
        sys.exit("REFUSED: results/registry.csv has no row for this use of validation-tier data (PROTOCOL section 8)")
    tf = ROOT / sc["twist_file"]
    if pl.sha256(tf) != sc["twist_file_sha256"]:
        sys.exit(f"REFUSED: {tf} is not the file this experiment was written against")
    recs = {r["id"]: r for r in catalog.load(sc["source"], sc["subset"])}
    stored = {r["id"]: r for r in pl.read_jsonl(tf)}
    final, counts = {}, collections.Counter()
    for oid, row in stored.items():
        v = (row.get("label") or {}).get("verdict")
        if v != "stable":
            counts[f"label verdict {v}"] += 1
            continue
        tw = rl.stored_twist_final(row, cfg)
        st = (tw or {}).get("status")
        counts[f"stable, twist status {st}"] += 1
        if st == "ok":
            final[oid] = tw
    if len(final) != int(sc["expected_eligible"]):
        sys.exit(f"REFUSED: {len(final)} eligible orbits, the specification says {sc['expected_eligible']}: {dict(counts)}")
    tstar = {oid: float(recs[oid]["given"]["T_star"]) for oid in final}
    order = sorted(final, key=lambda i: (tstar[i], i))
    chosen = order[:int(sc["n_orbits"])]
    pl.drop_error_lines(out / "prep.jsonl")
    items = [{"id": i, "rec": rrt.slim_rec(recs[i]), "cfg": cfg, "set": sc, "T_star": tstar[i], "twist": final[i],
              "stored_label": stored[i]["label"], "scores_raw_061": (stored[i]["twist"] or {}).get("scores_raw")}
             for i in chosen]
    info = jobs.run(rl.r2_prep_work, items, out / "prep.jsonl", workers=workers, chunksize=1, log_every=10)
    prep = {r["id"]: r for r in pl.read_jsonl(out / "prep.jsonl")}
    selected, failed = [], []
    for rank, oid in enumerate(chosen):
        p = prep.get(oid) or {}
        if p.get("status") != "ok":
            failed.append({"id": oid, "error": p.get("error")})
            continue
        row = _score_row(p, "experiment 061 (stored label: labeller A, rung 0, catalogue state)")
        row.update({"rank_by_T_star": rank, "T_star_catalogue": tstar[oid], "n_periods": p["horizon"]["n_periods"],
                    "mid": p["horizon"]["mid"], "verdict_record": p["label"].get("verdict"),
                    "margin_record": p["label"].get("margin"), "state_used": p["refine"]["state_used"],
                    "refine_tries": p["refine"]["tries"],
                    "T_star_recomputed": p["features"]["Tstar_times_M_2p5"],
                    "scores_vs_stored_scores_raw": p.get("scores_vs_stored_scores_raw")})
        selected.append(row)
    ties = [[a, b] for a, b in zip(chosen[:-1], chosen[1:]) if abs(tstar[a] - tstar[b]) <= 1e-9 * tstar[a]]
    cut = order[len(chosen)] if len(order) > len(chosen) else None
    res = {"set": "R2", "kind": sc["kind"], "text": sc["text"], "source": sc["source"], "subset": sc["subset"],
           "tier": "validation", "n_records": len(recs), "eligibility_counts": dict(counts), "n_eligible": len(final),
           "procedure": "records of the stored file with label verdict 'stable' and twist status 'ok' after "
                        "rfi.normal_form.apply_thresholds (frozen res_tol, err_tol); sorted by (given.T_star, id); "
                        "the first n_orbits",
           "n_want": int(sc["n_orbits"]), "n_selected": len(selected), "complete": len(selected) == int(sc["n_orbits"]),
           "failed": failed, "T_star_range": [tstar[chosen[0]], tstar[chosen[-1]]],
           "T_star_of_first_orbit_left_out": tstar[cut] if cut else None,
           "refine": {"closure_bound": sc["closure_refine_above"],
                      "above_bound": int(sum(bool(s["refine_attempted"]) for s in selected)),
                      "refined_and_used": int(sum(bool(s["refine_accepted"]) for s in selected)),
                      "closure_catalogue_max": max((s["closure_catalogue"] for s in selected), default=None),
                      "closure_used_max": max((s["closure_used"] for s in selected), default=None)},
           "horizon_periods_min_max": [min(s["n_periods"] for s in selected), max(s["n_periods"] for s in selected)]
           if selected else None,
           "S0_sources": dict(collections.Counter(s["S0_source"] for s in selected)),
           "selected": selected,
           "checks": {"consecutive_orbits_with_equal_T_star": ties,
                      "max_relative_difference_T_star_catalogue_vs_recomputed": max(
                          (abs(s["T_star_recomputed"] - s["T_star_catalogue"]) / s["T_star_catalogue"] for s in selected),
                          default=None),
                      "max_relative_difference_scores_vs_stored_scores_raw": max(
                          (v for s in selected for v in (s["scores_vs_stored_scores_raw"] or {}).values() if v is not None),
                          default=None)}}
    add_orbit_identity(res)
    return res, info


# ---------------------------------------------------------------------------------------------
# Amendment 3: descriptive checks shared by R2b and R4 (they change no selection)
# ---------------------------------------------------------------------------------------------
def earlier_neighbour_orbits(rcfg):
    """Orbit ids that have neighbourhood measurements in the files of earlier experiments named
    in the config (descriptive_checks.earlier_neighbour_files): {file: sorted ids}."""
    found = {}
    for rel in (rcfg.get("descriptive_checks") or {}).get("earlier_neighbour_files", []):
        f = ROOT / rel
        if not f.exists():
            found[rel] = None
            continue
        ids = set()
        for r in pl.read_jsonl(f):
            v = r.get("orbit") or str(r.get("id", "")).split("|")[0]
            if v:
                ids.add(str(v))
        found[rel] = sorted(ids)
    return found


def _sample_ids(path):
    return {s["id"] for s in json.loads(pathlib.Path(path).read_text())["sample"]}


# ---------------------------------------------------------------------------------------------
# R4 (Amendment 3)
# ---------------------------------------------------------------------------------------------
def prepare_r4(sc, rcfg, cfg, out, workers):
    if catalog.tier(sc["source"], sc["subset"]) != "dev":
        sys.exit("REFUSED: R4 must be a development-tier subset")
    lf = ROOT / sc["labels_file"]
    if pl.sha256(lf) != sc["labels_file_sha256"]:
        sys.exit(f"REFUSED: {lf} is not the file this experiment was written against")
    stored = {r["id"]: r for r in pl.read_jsonl(lf)}
    recs = {r["id"]: r for r in catalog.load(sc["source"], sc["subset"])}
    if set(stored) != set(recs):
        sys.exit(f"REFUSED: the ids of {lf} are not the ids of {sc['source']}/{sc['subset']}")
    stable = sorted(i for i, r in stored.items() if r.get("verdict") == "stable")
    excl, excl_counts = set(), {}
    for rel in sc["exclude_samples"]:
        ids = _sample_ids(ROOT / rel)
        excl_counts[rel] = {"orbits_in_sample": len(ids), "of_them_linearly_stable_candidates": len(ids & set(stable)),
                            "sha256": pl.sha256(ROOT / rel)}
        excl |= ids
    cand = [i for i in stable if i not in excl]
    extra = {"labels_file": sc["labels_file"], "verdicts_in_labels_file": dict(collections.Counter(
                 str(r.get("verdict")) for r in stored.values())),
             "linearly_stable_in_labels_file": len(stable), "excluded_samples": excl_counts,
             "excluded_orbits_distinct": len(excl), "excluded_linearly_stable_candidates": len(set(stable) & excl),
             "candidates": len(cand)}
    res, info = walk_set("R4", sc, rcfg, cfg, out, workers, recs, cand, extra=extra)
    res.update({"source": sc["source"], "subset": sc["subset"], "tier": "dev", "n_records": len(recs)})
    sel = [s["id"] for s in res["selected"]]
    chk = res["checks"]
    chk["selected_in_an_excluded_sample"] = sorted(set(sel) & excl)          # must be empty
    # the stored label that listed the candidate against the label computed here (frozen worker)
    walked = {r["id"]: r for r in pl.read_jsonl(out / "labels.jsonl")}
    chk["walked_orbits_whose_label_here_is_not_stable"] = sorted(
        w["id"] for w in res["walk"] if (walked.get(w["id"]) or {}).get("verdict") != "stable")
    chk["max_relative_difference_margin_stored_vs_here_selected"] = max(
        (abs(walked[i]["margin"] - stored[i]["margin"]) / abs(stored[i]["margin"]) for i in sel), default=None)
    chk["selected_whose_state_used_is_not_stable"] = sorted(
        w["id"] for w in res["walk"] if w["selected"] and w["verdict_state_used"] != "stable")
    # the rotation angle of the records, passed on unchanged (slim_rec -> prep_work)
    th_rec = sorted({float(recs[i].get("relative_rotation") or 0.0) for i in sel})
    th_used = sorted({float(s["relative_rotation"]) for s in res["selected"]})
    exp = float(sc["expected_relative_rotation"])
    chk["relative_rotation"] = {"specification": exp, "distinct_values_in_the_selected_records": th_rec,
                                "largest_difference_from_specification_records": max((abs(t - exp) for t in th_rec), default=None),
                                "range_of_the_states_used": [th_used[0], th_used[-1]] if th_used else None,
                                "largest_difference_from_specification_states_used": max((abs(t - exp) for t in th_used), default=None)}
    if th_rec and max(abs(t - exp) for t in th_rec) > 1e-12:
        sys.exit(f"REFUSED: a selected record has a relative rotation other than {exp}: {th_rec}")
    # the three ways of writing "shuffle the sorted ids with the default generator" give one order
    import numpy as np
    ids_sorted = sorted(cand)
    a = [ids_sorted[i] for i in np.random.default_rng(int(rcfg["seed"])).permutation(len(ids_sorted))]
    b = list(ids_sorted)
    np.random.default_rng(int(rcfg["seed"])).shuffle(b)
    c = [str(x) for x in np.random.default_rng(int(rcfg["seed"])).permutation(np.array(ids_sorted, dtype=object))]
    chk["shuffle_forms_agree"] = {"permutation_of_indices (used)": True, "shuffle_of_the_list": a == b,
                                  "permutation_of_the_id_array": a == c}
    early = earlier_neighbour_orbits(rcfg)
    chk["selected_with_neighbour_results_in_earlier_files"] = {
        f: (None if ids is None else sorted(set(sel) & set(ids))) for f, ids in early.items()}
    add_orbit_identity(res)
    return res, info


# ---------------------------------------------------------------------------------------------
# R2b (Amendment 3)
# ---------------------------------------------------------------------------------------------
def prepare_r2b(sc, rcfg, cfg, out, workers):
    import pandas as pd
    if catalog.tier(sc["source"], sc["subset"]) != "validation":
        sys.exit("REFUSED: R2b is defined on the validation-tier subset hristov/stab971")
    reg = (ROOT / "results" / "registry.csv").read_text()
    if not any("090_replication" in ln and sc["registry_marker"] in ln for ln in reg.splitlines()):
        sys.exit("REFUSED: results/registry.csv has no row for this use of validation-tier data (PROTOCOL section 8)")
    tf, xf = ROOT / sc["twist_file"], ROOT / sc["orbit_index"]
    if pl.sha256(tf) != sc["twist_file_sha256"]:
        sys.exit(f"REFUSED: {tf} is not the file this experiment was written against")
    if pl.sha256(xf) != sc["orbit_index_sha256"]:
        sys.exit(f"REFUSED: {xf} is not the file this experiment was written against")
    recs = {r["id"]: r for r in catalog.load(sc["source"], sc["subset"])}
    stored = {r["id"]: r for r in pl.read_jsonl(tf)}
    final, counts = {}, collections.Counter()
    for oid, row in stored.items():
        v = (row.get("label") or {}).get("verdict")
        if v != "stable":
            counts[f"label verdict {v}"] += 1
            continue
        tw = rl.stored_twist_final(row, cfg)
        st = (tw or {}).get("status")
        counts[f"stable, twist status {st}"] += 1
        if st == "ok":
            final[oid] = tw
    if len(final) != int(sc["expected_eligible"]):
        sys.exit(f"REFUSED: {len(final)} eligible records, the specification says {sc['expected_eligible']}: {dict(counts)}")
    # reduction to distinct orbits: first record by id of each orbit_id
    d = pd.read_parquet(xf, columns=["record_id", "orbit_id"], filters=[("record_id", "in", sorted(final))])
    orbit_of = dict(zip(d["record_id"], d["orbit_id"]))
    miss = sorted(set(final) - set(orbit_of))
    if miss or len(d) != len(final):
        sys.exit(f"REFUSED: {len(miss)} eligible records are not (or not once) in the orbit index: {miss[:5]}")
    groups = collections.defaultdict(list)
    for rid in sorted(final):
        groups[orbit_of[rid]].append(rid)
    rep_of = {oid: g[0] for oid, g in groups.items()}                  # g is sorted: g[0] is the first id
    tstar = {i: float(recs[i]["given"]["T_star"]) for i in final}
    order = sorted(rep_of.values(), key=lambda i: (tstar[i], i))
    # scores of every eligible record from its stored twist (no integration), for the comparison
    # of the records of one orbit; the labeller's stored margin is S0, as in R2
    scq = cfg["scores"]

    def stored_scores(i):
        s_ = rl.nf.scores(final[i], q=int(scq["q"]), nu=float(scq["nu"]), q_twist=int(scq["q_twist"]))
        s_["S0_margin"] = stored[i]["label"].get("margin")
        return s_
    all_scores = {i: stored_scores(i) for i in final}
    names = ("S0_margin", "S1_resdist", "S2_twist_reach", "S3_nf_radius", "S4_combined", "S5_twist_cond")
    multi = []
    for oid, g in groups.items():
        if len(g) < 2:
            continue
        row = {"orbit_id": oid, "records": g, "T_star": [tstar[i] for i in g]}
        for k in names:
            v = [all_scores[i].get(k) for i in g]
            row[k] = v
            row[k + "_max_over_min"] = (max(v) / min(v)) if all(x is not None and x > 0 for x in v) else None
        multi.append(row)
    # the earlier set R2 (which records and orbits it measured, at the horizon rule of Amendment 1)
    r2 = json.loads((ROOT / sc["earlier_set"]).read_text())
    r2_ids = {s["id"] for s in r2["selected"]}
    r2_orbits = {orbit_of.get(i) for i in r2_ids}
    pl.drop_error_lines(out / "prep.jsonl")
    items = [{"id": i, "rec": rrt.slim_rec(recs[i]), "cfg": cfg, "set": sc, "T_star": tstar[i], "twist": final[i],
              "stored_label": stored[i]["label"], "scores_raw_061": (stored[i]["twist"] or {}).get("scores_raw")}
             for i in order]
    info = jobs.run(rl.r2_prep_work, items, out / "prep.jsonl", workers=workers, chunksize=1, log_every=20)
    prep = {r["id"]: r for r in pl.read_jsonl(out / "prep.jsonl")}
    selected, failed, not_followable = [], [], []
    for rank, oid in enumerate(order):
        p = prep.get(oid) or {}
        if p.get("status") != "ok":
            failed.append({"id": oid, "error": p.get("error")})
            continue
        row = _score_row(p, "experiment 061 (stored label: labeller A, rung 0, catalogue state)")
        row.update({"rank_by_T_star": rank, "T_star_catalogue": tstar[oid], "n_periods": p["horizon"]["n_periods"],
                    "mid": p["horizon"]["mid"], "verdict_record": p["label"].get("verdict"),
                    "margin_record": p["label"].get("margin"), "state_used": p["refine"]["state_used"],
                    "followable": p.get("followable"),
                    "records_of_this_orbit_among_the_eligible": groups[orbit_of[oid]],
                    "record_measured_in_R2": bool(oid in r2_ids), "orbit_measured_in_R2": bool(orbit_of[oid] in r2_orbits),
                    "T_star_recomputed": p["features"]["Tstar_times_M_2p5"],
                    "scores_vs_stored_scores_raw": p.get("scores_vs_stored_scores_raw")})
        if not p.get("followable"):
            not_followable.append({"id": oid, "orbit_id": orbit_of[oid], "T_star": tstar[oid],
                                   "closure_after_one_period": p["refine"]["closure_used"],
                                   "bound": sc["closure_exclude_above"], "scores": row["scores"]})
            continue
        selected.append(row)
    clo = sorted(p["refine"]["closure_used"] for p in prep.values() if p.get("status") == "ok" and p["id"] in set(order))
    n_dist = len(order)
    res = {"set": "R2b", "kind": sc["kind"], "text": sc["text"], "source": sc["source"], "subset": sc["subset"],
           "tier": "validation", "n_records": len(recs), "eligibility_counts": dict(counts), "n_eligible": len(final),
           "procedure": "records of the stored file with label verdict 'stable' and twist status 'ok' after "
                        "rfi.normal_form.apply_thresholds (frozen res_tol, err_tol); orbit_id of each from the orbit "
                        "index; the first record by id of each orbit_id; sorted by (given.T_star, id); orbits whose "
                        "catalogue state does not close to closure_exclude_above after one period in double "
                        "precision are listed in not_followable_in_double_precision and are not in 'selected'",
           "n_distinct_orbits": n_dist,
           "records_per_orbit": {str(k): v for k, v in sorted(collections.Counter(len(g) for g in groups.values()).items())},
           "n_not_followable": len(not_followable), "not_followable_in_double_precision": not_followable,
           "n_want": n_dist - len(not_followable), "n_selected": len(selected),
           "complete": bool(not failed and len(selected) == n_dist - len(not_followable)),
           "failed": failed, "T_star_range": [tstar[order[0]], tstar[order[-1]]],
           "T_star_of_first_orbit_left_out": None,
           "refine": {"closure_bound": sc["closure_refine_above"], "closure_exclude_above": sc["closure_exclude_above"],
                      "above_bound": 0, "refined_and_used": int(sum(bool(s["refine_accepted"]) for s in selected)),
                      "closure_catalogue_max": max((s["closure_catalogue"] for s in selected), default=None),
                      "closure_used_max": max((s["closure_used"] for s in selected), default=None),
                      "closure_all_distinct_orbits_min_median_max": [clo[0], clo[len(clo) // 2], clo[-1]] if clo else None,
                      "orbits_with_closure_above_1e-9": int(sum(c > 1e-9 for c in clo)),
                      "orbits_with_closure_above_1e-12": int(sum(c > 1e-12 for c in clo))},
           "horizon_periods_min_max": [min(s["n_periods"] for s in selected), max(s["n_periods"] for s in selected)]
           if selected else None,
           "horizon_counts": {str(k): v for k, v in sorted(collections.Counter(s["n_periods"] for s in selected).items())},
           "S0_sources": dict(collections.Counter(s["S0_source"] for s in selected)),
           "selected": selected,
           "checks": {"consecutive_orbits_with_equal_T_star": [[a, b] for a, b in zip(order[:-1], order[1:])
                                                               if abs(tstar[a] - tstar[b]) <= 1e-9 * tstar[a]],
                      "max_relative_difference_T_star_catalogue_vs_recomputed": max(
                          (abs(s["T_star_recomputed"] - s["T_star_catalogue"]) / s["T_star_catalogue"] for s in selected),
                          default=None),
                      "max_relative_difference_scores_vs_stored_scores_raw": max(
                          (v for s in selected for v in (s["scores_vs_stored_scores_raw"] or {}).values() if v is not None),
                          default=None),
                      "relative_rotation_values_selected": sorted({float(s["relative_rotation"]) for s in selected}),
                      "earlier_set_R2": {"records_of_R2": len(r2_ids), "distinct_orbits_of_R2": len(r2_orbits),
                                         "selected_whose_record_was_measured_in_R2": int(sum(s["record_measured_in_R2"] for s in selected)),
                                         "selected_whose_orbit_was_measured_in_R2": int(sum(s["orbit_measured_in_R2"] for s in selected)),
                                         "selected_not_measured_before_in_R2": int(sum(not s["orbit_measured_in_R2"] for s in selected))},
                      "records_of_one_orbit": {
                          "orbits_with_more_than_one_eligible_record": len(multi), "groups": multi,
                          "largest_ratio_within_a_group": {k: max((r[k + "_max_over_min"] for r in multi if r[k + "_max_over_min"]), default=None)
                                                           for k in names},
                          "median_ratio_within_a_group": {k: (sorted(r[k + "_max_over_min"] for r in multi if r[k + "_max_over_min"])[
                              len([r for r in multi if r[k + "_max_over_min"]]) // 2] if any(r[k + "_max_over_min"] for r in multi) else None)
                              for k in names},
                          "groups_with_S4_differing_by_more_than_1_percent": int(sum(
                              bool(r["S4_combined_max_over_min"] and r["S4_combined_max_over_min"] > 1.01) for r in multi)),
                          "groups_with_S2_differing_by_more_than_1_percent": int(sum(
                              bool(r["S2_twist_reach_max_over_min"] and r["S2_twist_reach_max_over_min"] > 1.01) for r in multi))}}}
    # the same orbits under other ids (identity columns of the index only; no stability field is read)
    try:
        oids = sorted(rep_of)
        o = pd.read_parquet(xf, columns=["record_id", "orbit_id", "source", "subset", "tier", "is_view"],
                            filters=[("orbit_id", "in", oids)])
        o = o[~((o["source"] == sc["source"]) & (o["subset"] == sc["subset"]))]
        sel_orb = {orbit_of[s["id"]] for s in selected}
        o = o[o["orbit_id"].isin(sel_orb)]
        early = earlier_neighbour_orbits(rcfg)
        other_ids = set(o["record_id"]) | {s["id"] for s in selected}
        by_orbit = collections.defaultdict(list)
        for rid, oid_, src, sub, tr in zip(o["record_id"], o["orbit_id"], o["source"], o["subset"], o["tier"]):
            by_orbit[oid_].append(f"{src}/{sub} [{tr}] {rid}")
        res["checks"]["same_orbit_in_other_subsets"] = {
            "selected_orbits_also_listed_elsewhere": int(o["orbit_id"].nunique()),
            "records_by_subset_and_tier": {f"{a}/{b} [{c}]": int(n) for (a, b, c), n in
                                           o.groupby(["source", "subset", "tier"]).size().items()},
            "selected_orbits_by_tier_of_the_other_record": {str(t): int(n) for t, n in o.groupby("tier")["orbit_id"].nunique().items()},
            "by_orbit": {k: v for k, v in sorted(by_orbit.items())},
            "with_neighbour_results_in_earlier_files": {f: (None if ids is None else sorted(other_ids & set(ids)))
                                                        for f, ids in early.items()}}
    except Exception as exc:  # noqa: BLE001
        res["checks"]["same_orbit_in_other_subsets"] = {"available": False, "error": repr(exc)[:200]}
    add_orbit_identity(res)
    return res, info


# ---------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("set", choices=rl.ALL_SETS)
    ap.add_argument("--config", default=None,
                    help="default: config_replication.json (R1, R2, R3), config_amendment3.json (R2b, R4)")
    ap.add_argument("--out-root", default=None)
    ap.add_argument("--workers", type=int, default=None)
    ap.add_argument("--sealed-run-finished", action="store_true",
                    help="R1 only: the coordinator has said that the sealed run has ended")
    ap.add_argument("--orbit-file", default=None, help="R1 only: another post-freeze orbit file (code tests)")
    a = ap.parse_args()

    rcfg, cfg_path, cfg_sha = rl.load_config(a.config or rl.default_config(a.set))
    if a.set not in rcfg["sets"]:
        sys.exit(f"REFUSED: set {a.set} is not defined in {cfg_path.name}")
    niceness = rl.be_nice(int(rcfg["nice"]))
    workers = rl.n_workers(rcfg, a.workers)
    cfg = rl.effective_config(rcfg, rl.frozen_config(rcfg))
    sc = rcfg["sets"][a.set]
    out = rl.set_dir(a.out_root or (ROOT / rcfg["out_root"]), a.set)
    if a.set == "R1":      # the guard comes before anything is created or opened
        f = pathlib.Path(a.orbit_file).resolve() if a.orbit_file else (ROOT / sc["orbit_file"]).resolve()
        if rl.SEALED_RUN_DIR.resolve() in f.parents and not a.sealed_run_finished:
            sys.exit(f"REFUSED before opening anything: {f} is inside the folder of the sealed run. Start R1 with "
                     "--sealed-run-finished only after the coordinator has said that the run has ended.")
    rl.open_run_folder(out, rcfg, cfg_path, cfg_sha, a.set, cfg, SCRIPT)
    t0 = time.time()
    print(f"[{time.strftime('%H:%M:%S')}] prepare {a.set} -> {out} (workers {workers}, nice {niceness})", flush=True)
    if a.set == "R3":
        res, info = prepare_r3(sc, rcfg, cfg, out, workers)
    elif a.set == "R2":
        res, info = prepare_r2(sc, rcfg, cfg, out, workers)
    elif a.set == "R2b":
        res, info = prepare_r2b(sc, rcfg, cfg, out, workers)
    elif a.set == "R4":
        res, info = prepare_r4(sc, rcfg, cfg, out, workers)
    else:
        res, info = prepare_r1(sc, rcfg, cfg, out, workers, a)
    res["config_sha256"] = cfg_sha
    pl.write_json(out / "set.json", res)
    est = _cost(res["selected"], rcfg, out)
    rl.log_stage(out, SCRIPT, "prepare", t0, {"jobs": info, "n_selected": res["n_selected"], "complete": res["complete"],
                                              "cost_estimate_cpu_hours": est["cpu_hours_total"]})

    def tally(x, name):
        if not isinstance(x, dict):
            return 0
        v = x.get(name)
        own = int(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else 0
        return own + sum(tally(y, name) for y in x.values() if isinstance(y, dict)) + sum(
            tally(y, name) for z in x.values() if isinstance(z, list) for y in z)
    if a.set == "R2b":
        print(f"set R2b: {res['n_eligible']} eligible records are {res['n_distinct_orbits']} distinct orbits; "
              f"{res['n_not_followable']} not followable in double precision (closure after one period above "
              f"{sc['closure_exclude_above']:g}): {[x['id'] for x in res['not_followable_in_double_precision']]}", flush=True)
    print(f"set {a.set}: {res['n_selected']} of {res['n_want']} orbits selected from {res['n_eligible']} eligible"
          + (f"; walked {res['walked_until_index'] + 1} orbits" if res.get("walked_until_index") is not None else ""),
          flush=True)
    print(f"cost estimate (all neighbours alive; 050 README section 10): {est['cpu_hours_total']:.1f} CPU hours for "
          f"{len(est['orbits'])} orbits; budget {est['budget_cpu_hours']} CPU hours; over budget: {est['over_budget']}",
          flush=True)
    print(f"RESUME SUMMARY prepare {a.set}: jobs run now {tally(info, 'ran')}, already done and skipped "
          f"{tally(info, 'skipped')}; wall {time.time() - t0:.0f} s", flush=True)
    if not res["complete"]:
        if res.get("exhausted"):
            print(f"NOTE: set {a.set} has {res['n_selected']} orbits, fewer than the {res['n_want']} of the specification: "
                  "every eligible orbit was walked. The set is what exists; the bar's own rule (fewer than 30 orbits: "
                  "uninformative) applies to it.", flush=True)
        else:
            sys.exit(f"set {a.set} is NOT complete: {res['n_selected']} of {res['n_want']} orbits")


if __name__ == "__main__":
    main()
