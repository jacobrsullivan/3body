"""Experiment 114, step 2: is the family usable by the campaign's code? A coarse grid.
(Family hier114 by default; the fallback family hpro114 with the environment variable
RFI114_FAMILY=pro, which also moves every output to results/114_unseen_family/prograde/.)

DEVELOPMENT PHASE, BLIND (see u_lib.py): for no grid point is a prediction of a radius computed.
Computes on GRID POINTS only: never on a member of pilot_list() or test_list() (asserted: no
grid point coincides with a list member; the worker refuses test ids).

Two grids (records built by the family module's try_record; constants in GRIDS below):
  region   cell centres of a 4 x 4 x 40 partition of the box q_in in [0.20, 0.60],
           q_out in [0.20, 0.80], log X in [log 1, log 8] for hier114 and [log 3, log 16] for
           hpro114  (640 points)
  edge     four mass pairs x nominal period ratios below the box (hier114: 7 from 0.70 to 0.98;
           hpro114: 6 from 2.4 to 2.9) and above it (hier114: 7 from 10 to 64; hpro114: 5 from 20
           to 64): where does the refinement stop giving the intended orbit, and where does the
           twist status stop being ok?

Per grid point:
  - the generator: Newton refinement of the two-circle guess, identity check, closure over the
    full relative period (unseen_family.refine_member);
  - with the frozen workers, scores switched off (u_lib.prepare_blind): labeller A at rung 0,
    twist status with the frozen thresholds, stability angles and Krein signs, orbit scales and
    integration steps;
  - K and the mismatch of the state at T / K, K = 2..6 (g06_primitive.work);
  - the scope condition of round 3 at 2,000 periods (u_lib.scope_of);
  - mu, the largest multiplier modulus (label_v2.orbit_context);
  - the size of the sampler's level correction (8 draws at each of rho = 0.003, 0.01, 0.03, 0.1);
  - on every 8th region point: the CPU time of ONE neighbour run at rho = 1e-5 over 2,000 periods
    with the frozen run settings (cost only; its end status is stored, its label is not formed).

Run from the campaign folder (run time in README.md section 10):
    nice -n 5 .env/bin/python -B experiments/114_unseen_family/u02_grid.py --workers 2
Writes results/114_unseen_family/grid.jsonl (one line per grid point; resumable) and
grid_summary.json.
"""
from __future__ import annotations

import argparse
import collections
import math
import time

import u_lib as U
from u_lib import nb, np, uf

N_QI, N_QO, N_X = 4, 4, 40
EDGE_MASSES = ((0.25, 0.30), (0.25, 0.70), (0.55, 0.30), (0.55, 0.70))
#: per family: the box of the region grid (fixed here, not read from the family's REGION), the
#: nominal period ratios of the edge scan below and above it, and the bands of the summary
GRIDS = {
    "hier114": {"box": {"q_in": (0.20, 0.60), "q_out": (0.20, 0.80), "X": (1.0, 8.0)},
                "edge_low": (0.70, 0.75, 0.80, 0.85, 0.90, 0.95, 0.98),
                "edge_high": (10.0, 12.0, 16.0, 24.0, 32.0, 48.0, 64.0),
                "bands": [1.0, 1.3, 1.7, 2.3, 3.2, 4.5, 6.0, 8.0]},
    "hpro114": {"box": {"q_in": (0.20, 0.60), "q_out": (0.20, 0.80), "X": (3.0, 16.0)},
                "edge_low": (2.4, 2.5, 2.6, 2.7, 2.8, 2.9),
                "edge_high": (20.0, 24.0, 32.0, 48.0, 64.0),
                "bands": [3.0, 3.5, 4.0, 4.6, 5.5, 7.0, 9.0, 12.0, 16.0]},
}
GRID_BOX = GRIDS[uf.SOURCE]["box"]
EDGE_X_LOW, EDGE_X_HIGH = GRIDS[uf.SOURCE]["edge_low"], GRIDS[uf.SOURCE]["edge_high"]
SHIFT_RHOS = (0.003, 0.01, 0.03, 0.1)
N_SHIFT = 8
COST_EVERY = 8
COST_RHO = 1e-5


def centres(lo, hi, n):
    return [lo + (i + 0.5) * (hi - lo) / n for i in range(n)]


def region_points():
    B = GRID_BOX
    qis, qos = centres(*B["q_in"], N_QI), centres(*B["q_out"], N_QO)
    xs = [math.exp(v) for v in centres(math.log(B["X"][0]), math.log(B["X"][1]), N_X)]
    return [(a, b, x) for x in xs for a in qis for b in qos]


def edge_points():
    return [(a, b, x) for x in EDGE_X_LOW + EDGE_X_HIGH for (a, b) in EDGE_MASSES]


def gid(p):
    return uf.PREFIX + "-G-qi%.4f-qo%.4f-X%.5f" % p


def work(item):
    cfg, (a, b, x) = item["cfg"], item["p"]
    U.guard_not_test(item["id"])
    t0 = time.process_time()
    out = {"id": item["id"], "grid": item["grid"], "q_in": a, "q_out": b, "X": x, "masses": list(uf.masses_from(a, b)),
           "theta": uf.theta_of(x)}
    try:
        rec, info = uf.try_record(a, b, x, rid=item["id"])
        idn = info.get("identity") or {}
        out.update({"converged": info["converged"], "accepted": info["accepted"], "newton_iters": info["iters"],
                    "newton_residual": info["residual"], "newton_error": info["error"],
                    "closure_full_period": info.get("closure_full_period"), "identity": idn,
                    "guess": {k: info["guess"][k] for k in ("x1", "T", "a_out")}, "route": info.get("route", "direct"),
                    "continuation": info.get("continuation"),
                    "solution": info.get("solution")})
        if rec is None:
            out["status"] = "not_a_member"
            out["cpu"] = time.process_time() - t0
            return U.nf.jsonable(out)
        p = U.prepare_blind(rec, cfg)
        if p.get("status") != "ok":
            raise RuntimeError("prep: " + str(p.get("error")))
        lab, labp, tw, orb = p["label_record"], p["label"], p["twist"], p["orb"]
        un = tw.get("unreliable") or {}
        out.update({
            "verdict": lab.get("verdict"), "margin": lab.get("margin"), "margin_err": lab.get("margin_err"),
            "decided_by": lab.get("decided_by"), "label_angles": lab.get("angles_turns"), "lam_max": lab.get("lam_max"),
            "verdict_prep_state": labp.get("verdict"),
            "closure_prep": p["refine"]["closure_catalogue"], "refine_attempted_by_prep": p["refine"]["attempted"],
            "twist_status": tw.get("status"), "twist_first_pass": tw.get("first_pass_status"), "twist_error": tw.get("error"),
            "omega": tw.get("omega") or un.get("omega"), "sigma": tw.get("sigma") or un.get("sigma"),
            "tau_err_rel": tw.get("tau_err_rel") or un.get("tau_err_rel"),
            "delta4": tw.get("delta4"), "delta4_k": tw.get("delta4_k"), "delta_by_order": tw.get("delta_by_order"),
            "ell": orb["ell"], "u": orb["u"], "d_min_over_r_max": orb["d_min"] / orb["r_max"],
            "steps_per_period": orb["steps_per_period"], "samples_per_period": orb["samples_per_period"],
            "rigid": orb["rigid"], "energy": orb["energy"], "period": orb["period"],
            "scale_free_period": orb["scale_free_period"], "cpu_prep": p["cpu_prep"], "cpu_twist": p["cpu_twist"],
        })
        K, m = 1, (0, 0)
        if out["omega"] is not None:
            pr = U.primitive_of(p)
            K, m = pr["K"], tuple(pr["m"])
            out.update({"K": K, "m": list(m), "mismatch_at_T_over_K": pr["mismatch_at_T_over_K"]})
        out["scope"] = U.scope_of(p, K, m)
        ctx = U.label_context(orb)
        out["mu"], out["normal_dim"] = ctx["mu"], ctx["normal_dim"]
        out["level_shift"] = U.level_shifts(orb, SHIFT_RHOS, N_SHIFT, cfg["o3"]["run"]["base_seed"])
        if item.get("cost"):
            job = nb.make_jobs(orb, [COST_RHO], 1, U.run_config(cfg), tag="cost")[0]
            r = U.rrt.neighbour_work(job)
            out["cost_run"] = {"rho": COST_RHO, "status": r.get("status"), "periods_reached": r.get("t_end"),
                               "cpu_integrate": r.get("cpu_integrate"), "cpu_indicators": r.get("cpu_indicators")}
        out["status"] = "ok"
    except Exception as exc:  # noqa: BLE001
        out["status"] = "error"
        out["error"] = repr(exc)[:400]
    out["cpu"] = time.process_time() - t0
    return U.nf.jsonable(out)


def q(vals, ps=(0, 5, 25, 50, 75, 95, 100)):
    v = np.asarray([x for x in vals if x is not None and math.isfinite(x)], dtype=float)
    if not len(v):
        return None
    return {"n": int(len(v)), **{"p%d" % p: float(np.percentile(v, p)) for p in ps}}


def block(rows):
    """Summary of a list of grid rows."""
    n = len(rows)
    acc = [r for r in rows if r.get("accepted")]
    ok = [r for r in acc if r.get("status") == "ok"]
    st = [r for r in ok if r["verdict"] == "stable"]
    un = [r for r in ok if r["verdict"] == "unstable"]
    insc = [r for r in ok if r["scope"]["in_scope"]]
    out = {"points": n, "newton_converged": sum(bool(r.get("converged")) for r in rows), "accepted_as_member": len(acc),
           "prepared_ok": len(ok), "errors": [r["id"] + ": " + str(r.get("error")) for r in acc if r.get("status") == "error"][:10],
           "verdicts": dict(collections.Counter(r["verdict"] for r in ok)),
           "share_linearly_stable_of_accepted": len(st) / len(ok) if ok else None,
           "in_scope": len(insc), "share_in_scope_of_points": len(insc) / n if n else None,
           "share_in_scope_of_accepted": len(insc) / len(ok) if ok else None}
    if not ok:
        return out
    out["closure_full_period"] = q([r["closure_full_period"] for r in ok])
    out["newton_iters"] = dict(sorted(collections.Counter(r["newton_iters"] for r in ok).items()))
    out["route"] = dict(collections.Counter(r.get("route", "direct") for r in ok))
    out["min_outer_over_inner_distance"] = q([r["identity"]["min_outer_over_inner_distance"] for r in ok])
    out["twist_status_of_linearly_stable"] = dict(collections.Counter(r["twist_status"] for r in st))
    out["K_of_linearly_stable"] = dict(collections.Counter(r.get("K") for r in st))
    out["smallest_mismatch_at_T_over_K"] = q([min(r["mismatch_at_T_over_K"].values()) for r in st if r.get("mismatch_at_T_over_K")])
    out["krein_signs_of_linearly_stable"] = dict(collections.Counter(str(r.get("sigma")) for r in st))
    out["out_of_scope_reasons_linearly_stable"] = dict(collections.Counter(
        ("twist " + str(r["scope"]["twist_status"])) if not r["scope"]["twist_ok"]
        else "angle within 0.003 of 0 or 1/2" if not r["scope"]["away_from_0_and_half"]
        else "fewer than 20 turns" if not r["scope"]["enough_turns"]
        else "on a line" if r["scope"]["on_a_line"] else "in scope" for r in st))
    if st:
        om = np.array([r["omega"] for r in st if r.get("omega")], dtype=float)
        if len(om):
            out["omega_1"] = q(om[:, 0])
            out["omega_2"] = q(om[:, 1])
            out["half_minus_omega_2"] = q(0.5 - om[:, 1])
            out["omega_2_minus_omega_1"] = q(om[:, 1] - om[:, 0])
            out["turns_of_slow_angle_in_2000"] = q(2000 * om[:, 0])
            out["beats_of_the_two_angles_in_2000"] = q(2000 * (om[:, 1] - om[:, 0]))
        out["distance_from_0_or_half"] = q([r["scope"].get("distance_from_0_or_half") for r in st])
        out["delta4_nearest_line_order_le_4"] = q([r["delta4"] for r in st])
        out["delta4_line"] = dict(collections.Counter(str(r.get("delta4_k")) for r in st).most_common(8))
        out["delta4_below_1e-3"] = sum(1 for r in st if r.get("delta4") is not None and r["delta4"] < 1e-3)
        out["tau_err_rel"] = q([r["tau_err_rel"] for r in st])
        out["margin_linearly_stable"] = q([r["margin"] for r in st])
    if un:
        out["mu_linearly_unstable"] = q([r["mu"] for r in un])
        out["margin_linearly_unstable"] = q([r["margin"] for r in un])
        out["X_linearly_unstable"] = q([r["X"] for r in un])
    out["steps_per_period"] = q([r["steps_per_period"] for r in ok])
    out["samples_per_period"] = dict(collections.Counter(r["samples_per_period"] for r in ok))
    out["ell"] = q([r["ell"] for r in ok])
    out["d_min_over_r_max"] = q([r["d_min_over_r_max"] for r in ok])
    out["normal_dim"] = dict(collections.Counter(r["normal_dim"] for r in ok))
    out["level_shift_median_by_rho"] = {k: q([r["level_shift"][k]["median"] for r in ok]) for k in ok[0]["level_shift"]}
    out["level_shift_max_by_rho"] = {k: float(max(r["level_shift"][k]["max"] for r in ok)) for k in ok[0]["level_shift"]}
    out["cpu_prep"] = q([r["cpu_prep"] for r in ok])
    cr = [r["cost_run"] for r in ok if r.get("cost_run")]
    if cr:
        out["cost_run_one_neighbour_2000_periods"] = {
            "n": len(cr), "status": dict(collections.Counter(c["status"] for c in cr)),
            "cpu_seconds": q([(c["cpu_integrate"] or 0) + (c["cpu_indicators"] or 0) for c in cr])}
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--summary-only", action="store_true")
    a = ap.parse_args()
    w = U.workers(a.workers)
    print(U.BANNER, flush=True)
    cfg, sha = U.frozen_config()
    reg, edge = region_points(), edge_points()
    dj = uf.check_disjoint(reg + edge)
    items = [{"id": gid(p), "grid": "region", "p": p, "cfg": cfg, "cost": i % COST_EVERY == 0} for i, p in enumerate(reg)]
    items += [{"id": gid(p), "grid": "edge", "p": p, "cfg": cfg, "cost": False} for p in edge]
    assert len({it["id"] for it in items}) == len(items)
    U.OUT.mkdir(parents=True, exist_ok=True)
    out = U.OUT / "grid.jsonl"
    t0 = time.time()
    if not a.summary_only:
        U.pl.drop_error_lines(out)
        info = U.jobs.run(work, items, out, workers=w, log_every=100)
        print(f"ran {info['ran']}, skipped {info['skipped']}, failed {len(info['failed_ids'])}, {time.time() - t0:.0f} s", flush=True)
    rows = {r["id"]: r for r in U.read_jsonl(out)}
    rows = [rows[it["id"]] for it in items if it["id"] in rows]
    R = [r for r in rows if r["grid"] == "region"]
    E = [r for r in rows if r["grid"] == "edge"]
    # by band of the nominal period ratio
    edges = GRIDS[uf.SOURCE]["bands"]
    bands = {}
    for lo, hi in zip(edges[:-1], edges[1:]):
        rs = [r for r in R if lo <= r["X"] < hi]
        b = block(rs)
        bands["X %.1f to %.1f" % (lo, hi)] = {k: b.get(k) for k in (
            "points", "accepted_as_member", "verdicts", "in_scope", "out_of_scope_reasons_linearly_stable", "omega_1",
            "half_minus_omega_2", "omega_2_minus_omega_1", "beats_of_the_two_angles_in_2000", "steps_per_period",
            "mu_linearly_unstable", "cost_run_one_neighbour_2000_periods", "min_outer_over_inner_distance")}
    # the edge scan, per nominal period ratio
    edge_tab = []
    for x in EDGE_X_LOW + EDGE_X_HIGH:
        rs = [r for r in E if abs(r["X"] - x) < 1e-12]
        ok = [r for r in rs if r.get("status") == "ok"]
        edge_tab.append({"X": x, "points": len(rs), "newton_converged": sum(bool(r.get("converged")) for r in rs),
                         "accepted_as_member": sum(bool(r.get("accepted")) for r in rs),
                         "verdicts": dict(collections.Counter(r["verdict"] for r in ok)),
                         "twist_status": dict(collections.Counter(r["twist_status"] for r in ok)),
                         "in_scope": sum(r["scope"]["in_scope"] for r in ok),
                         "delta4_range": [min((r["delta4"] for r in ok if r.get("delta4") is not None), default=None),
                                          max((r["delta4"] for r in ok if r.get("delta4") is not None), default=None)],
                         "tau_err_rel_max": max((r["tau_err_rel"] for r in ok if r.get("tau_err_rel") is not None), default=None),
                         "level_shift_median_at_0.01_max": max((r["level_shift"]["0.01"]["median"] for r in ok), default=None)})
    # verdict map of the region: per X cell, the number of linearly unstable points among the 16 mass pairs
    xs = sorted({r["X"] for r in R})
    vmap = []
    for x in xs:
        rs = [r for r in R if r["X"] == x and r.get("status") == "ok"]
        vmap.append({"X": x, "linearly_stable": sum(r["verdict"] == "stable" for r in rs),
                     "linearly_unstable": sum(r["verdict"] == "unstable" for r in rs),
                     "undecided": sum(r["verdict"] not in ("stable", "unstable") for r in rs),
                     "in_scope": sum(r["scope"]["in_scope"] for r in rs),
                     "not_accepted": sum(1 for r in R if r["X"] == x and not r.get("accepted")),
                     "unstable_mass_pairs": sorted([round(r["q_in"], 3), round(r["q_out"], 3)] for r in rs if r["verdict"] == "unstable")})
    summary = {"status": U.BANNER, "frozen_config_sha256": sha, "grid_box": GRID_BOX, "partition": [N_QI, N_QO, N_X],
               "rows": len(rows), "expected_rows": len(items),
               "smallest_distance_test_candidate_to_grid_point_unit_box": dj.get("extra"),
               "smallest_distance_test_candidate_to_pilot_unit_box": dj.get("pilot"),
               "region": block(R), "region_by_band_of_X": bands, "region_verdicts_by_X": vmap, "edge_by_X": edge_tab,
               "cpu_seconds_total": float(sum(r.get("cpu", 0.0) for r in rows))}
    U.write_json(U.OUT / "grid_summary.json", summary)
    b = summary["region"]
    print("region: %d points, accepted %d, verdicts %s, in scope %d (%.1f %% of points)" % (
        b["points"], b["accepted_as_member"], b["verdicts"], b["in_scope"], 100 * b["share_in_scope_of_points"]))
    print("twist status of the linearly stable:", b.get("twist_status_of_linearly_stable"), " K:", b.get("K_of_linearly_stable"))
    print("out of scope (linearly stable):", b.get("out_of_scope_reasons_linearly_stable"))
    print("closure over the full relative period:", b.get("closure_full_period"))
    print("cost of one neighbour run of 2,000 periods:", b.get("cost_run_one_neighbour_2000_periods"))
    for e in edge_tab:
        print("edge X %5.2f: accepted %d of %d, verdicts %s, twist %s, in scope %d" % (
            e["X"], e["accepted_as_member"], e["points"], e["verdicts"], e["twist_status"], e["in_scope"]))
    print("CPU seconds", round(summary["cpu_seconds_total"]), " wall", round(time.time() - t0))


if __name__ == "__main__":
    main()
