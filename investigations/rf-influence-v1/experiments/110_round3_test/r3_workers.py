"""Experiment 110: worker functions (one call per orbit or per neighbour) of the round-3 pipeline.

STATUS ON 26 DECEMBER 2026: DEVELOPMENT PHASE. Nothing here is frozen.

The frozen workers of the first freeze are called unchanged:
    run_regular_test.label_work      labeller A at rung 0 (double precision)
    run_regular_test.prep_work       closure, refinement, label of the state used, twist, scores,
                                     scales of the orbit (stage "prep" of experiment 080)
    run_regular_test.neighbour_work  one neighbour run of rfi.neighbourhood (stage "neighbours")
These are the calls that experiments/090_replication made for the sets R3 and R4, so a neighbour
record written here has the fields of those sets. `neighbour_work` adds to the record:
    linear          {"<N>": {"span": P*, "excursion": L}} for every horizon N at which the
                    neighbour is regular before the "near" condition (label_v2.base_label). It is
                    the linear excursion that label v2 compares the stored excursion with
                    (label_v2.neighbour_linear). It depends on the orbit and on the draw, not on
                    the outcome of the run; it is computed only where the label needs it.
    cpu_linear, wall_seconds, cpu_total      timing

Added on 26 December 2026 (decision U5 of the coordinator: the labeller's verdict of every test
orbit is computed in preparation, after the freeze; no stored label decides anything):
    label_direct    labeller A at rung 0 for a record of the OPENED family
                    liliao_large/nonhier135445. `rfi.labels.label_record` refuses such a record
                    while RFI_UNSEAL_LOCKBOX is unset (it recognises the family by the record id),
                    and round 3 never sets that variable. `label_direct` therefore calls the
                    labeller's own rung-0 functions one by one (`ulp_perturbed`, `analyse_double`,
                    `redecide`), in the order and with the arguments of `label_record`. It is used
                    only when a set says label_source = "labeller_A_rung0_direct". On records that
                    `label_record` accepts it returns the same label (test_r3_ext.py).
"""
from __future__ import annotations

import time

import r3_lib as RL  # noqa: F401  (paths; one thread per process; guard)


def label_work(item):
    import run_regular_test as rrt
    return rrt.label_work(item)


def label_direct(rec, tol_pair=(1e-15, 1e-18)):
    """Rung 0 of labeller A (`rfi.labels.label_record` with max_rung = 0) without the test of the
    record id: three double-precision runs (roles of `labels.RUNG0_ROLES`) and the decision of
    `labels.redecide`. Returns the dict that `label_record` returns at rung 0."""
    from rfi import dynamics as dyn
    from rfi import labels
    RL.require_sealed()
    out = {"id": rec["id"], "runs": []}
    if labels.is_lockbox(rec):
        # Added by the protocol agent on 26 December 2026 (PROTOCOL_ROUND3.md section 8.5). Of the
        # records that the frozen labeller refuses, only those of the family opened by opening 1
        # are labelled here. Any other lock-box record gets the frozen function's own answer.
        from rfi_r3 import catalog_round3 as cat3
        if tuple(str(rec.get("id", "")).split(":")[:2]) != tuple(cat3.OPENED_FAMILY):
            out.update({"verdict": "sealed", "margin": float("nan"), "margin_err": float("inf"),
                        "error": "lock-box record of a subset that is not opened: no stability quantity is computed"})
            return out
    t0 = time.time()
    try:
        dim = rec["dim"]
        s0 = dyn.flatten(rec["q0"], rec["v0"])
        masses = [float(x) for x in rec["masses"]]
        T = float(rec["period"])
        th = float(rec.get("relative_rotation", 0.0) or 0.0)
        zero_L = labels._zero_L(s0, masses, dim)
        r0 = []
        for role, ti, seed in labels.RUNG0_ROLES:
            start = labels.ulp_perturbed(s0, masses, dim, seed) if seed is not None else s0
            run = labels.analyse_double(start, masses, T, dim, th, zero_L=zero_L, tol=tol_pair[ti])
            run["role"], run["ulp_seed"] = role, seed
            r0.append(run)
        out["runs"] = r0
        labels.redecide(out, labels.CLOSURE_OK, labels.LADDER)
        out["seconds"] = time.time() - t0
        out["cpu_seconds"] = sum(r.get("cpu_seconds", 0.0) for r in out["runs"])
    except Exception as exc:  # noqa: BLE001
        out.update({"verdict": "error", "error": repr(exc)[:300], "seconds": time.time() - t0})
    return out


def label_direct_work(item):
    """Worker: the slim label of `label_direct`, in the format of run_regular_test.label_work."""
    import run_regular_test as rrt
    from rfi import normal_form as nf
    lc = item["cfg"]
    if int(lc["max_rung"]) != 0:
        raise ValueError("label_direct covers rung 0 only; the frozen config must say max_rung = 0")
    lab = rrt.slim_label(label_direct(item["rec"], tol_pair=tuple(lc["tol_pair"])))
    lab["label_source"] = "labeller A, rung 0, its functions called one by one (r3_workers.label_direct)"
    return nf.jsonable(lab)


def prep_work(item):
    """The frozen preparation worker. With item["direct_label"] true and a label refused by the
    frozen worker (verdict `sealed`): the field `label_direct` is added, the rung-0 label of the
    state that is used (`work`), by `label_direct`.

    Added 26 December 2026 (review finding code-6). The frozen worker attempts the twist when the
    catalogue state or the state used is linearly stable by ITS OWN labels; for the opened family
    its own label of the state used is the refusal code, so only the label of the catalogue state
    (item["S_bin"]) is left. If that says "not linearly stable" (or was lost) while `label_direct`
    finds the state used linearly stable, the frozen worker left the twist out and the scope of
    the orbit was never evaluated. In that case the frozen worker is called once more with
    S_bin = 1, so that the twist is computed for the state that the verdict belongs to; the row
    keeps the first value as `S_bin_before_label_direct` and carries
    `twist_attempted_after_label_direct` = true."""
    import run_regular_test as rrt
    out = rrt.prep_work(item)
    if item.get("direct_label") and out.get("status") == "ok" and (out.get("label") or {}).get("verdict") == "sealed":
        from rfi import normal_form as nf
        lab = rrt.slim_label(label_direct(out["work"], tol_pair=tuple(item["cfg"]["labels"]["tol_pair"])))
        if needs_second_twist_pass(out, lab):
            first_s_bin = out.get("S_bin")
            out = rrt.prep_work(dict(item, S_bin=1))
            out["S_bin_before_label_direct"] = first_s_bin
            out["twist_attempted_after_label_direct"] = True
        out["label_direct"] = nf.jsonable(lab)
    return out


def needs_second_twist_pass(prep_row, direct_label):
    """True when the frozen worker left the twist out as "linearly unstable" although the label
    of the state used, computed by `label_direct`, says linearly stable or undecided."""
    status = str((prep_row.get("twist") or {}).get("status"))
    return status == "not_attempted_linearly_unstable" and (direct_label or {}).get("verdict") in ("stable", "undecided")


def predict_work(item):
    import r3_predict
    return r3_predict.predict_orbit(item)


def linear_for(orb, rec, base_seed, horizons, mu):
    """Linear excursions of one neighbour record at the horizons where label v2 needs them."""
    import label_v2 as V2
    need = [int(h) for h in horizons if V2.base_label(rec, h) == "regular"]
    if not need:
        return {}
    return V2.neighbour_linear(orb, rec, int(base_seed), need, float(mu))


def neighbour_work(job):
    """job: a job of rfi.neighbourhood.make_jobs with one more key, "mu" (largest multiplier
    modulus of the orbit, from stage 1)."""
    import run_regular_test as rrt
    t_wall, t_cpu = time.time(), time.process_time()
    res = rrt.neighbour_work(job)
    if res.get("status") != "error":
        t_lin = time.process_time()
        try:
            res["linear"] = linear_for(job["orb"], res, job["cfg"]["base_seed"], job["cfg"]["horizons"], job["mu"])
        except Exception as exc:  # noqa: BLE001
            res["linear"] = {}
            res["linear_error"] = repr(exc)[:300]
        res["cpu_linear"] = time.process_time() - t_lin
    res["wall_seconds"] = time.time() - t_wall
    res["cpu_total"] = time.process_time() - t_cpu
    return res
