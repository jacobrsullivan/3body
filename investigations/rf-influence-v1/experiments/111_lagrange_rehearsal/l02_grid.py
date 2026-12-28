"""Experiment 111, step 2: is the family usable by the campaign's code? A coarse grid.

DEVELOPMENT PHASE (round 3 rehearsal). Computes on GRID POINTS only: never on a member of
pilot_list() or test_list() (asserted: no grid point coincides with a list member, and the
worker refuses test ids). No neighbour run is made here.

Two grids (records built by lagrange_family.grid_points):
  region   cell centres of a 24 x 11 x 3 partition of the box beta in [0.08, 1.25],
           e in [0.05, 0.60], log10 q in [-1.5, 0]  (792 points)
  small_e  beta in {0.15, 0.30, 0.50, 0.95} x q in {0.1, 0.5} x 15 eccentricities from 1e-6 to
           0.15 (120 points): from which e upward does the frozen pipeline work as on a catalogue
           orbit?

Per grid point, with the frozen workers (l_lib.prepare): labeller A at rung 0, closure, twist with
the frozen thresholds, orbit scales and integration steps; then
  - the scope condition of round 3 at 2,000 periods (l_lib.scope_of);
  - K and the mismatch of the state at T / K, K = 2..6 (g06_primitive.work), when the twist is ok;
  - the reference angles of the 4 x 4 "essential" linear system of the elliptic Lagrange solution
    at (beta, e) (data/benchmarks/generators.py::lagrange_essential_matrix, the system printed in
    Hu, Long and Sun 2014, eq. 2.19, integrated with SciPy) for comparison with the campaign's
    angles: a check of the generator and of the pipeline together;
  - the size of the sampler's level correction (field level_shift of
    rfi.neighbourhood.sample_neighbour: 8 draws at each of rho = 0.003, 0.01, 0.03, 0.1; a draw
    integrates the reference orbit to its base point and nothing else).

Run from the campaign folder (about 6 minutes on 4 workers):
    nice -n 5 .env/bin/python experiments/111_lagrange_rehearsal/l02_grid.py --workers 4
Writes results/111_lagrange_rehearsal/grid.jsonl (one line per grid point; resumable) and
grid_summary.json.
"""
from __future__ import annotations

import argparse
import importlib.util
import math
import time

import l_lib as L
from l_lib import lf, nb, np

N_B, N_E, N_Q = 24, 11, 3
SMALL_E = (1e-6, 1e-5, 1e-4, 3e-4, 1e-3, 2e-3, 5e-3, 0.01, 0.02, 0.03, 0.05, 0.075, 0.10, 0.125, 0.15)
SMALL_B = (0.15, 0.30, 0.50, 0.95)
SMALL_Q = (0.1, 0.5)
SHIFT_RHOS = (0.003, 0.01, 0.03, 0.1)
N_SHIFT = 8
#: level shift the campaign recorded for its catalogue orbits (experiments/050_o3_dev/README.md,
#: section "Draw"): at most 0.05 at rho = 0.01
CATALOGUE_SHIFT_AT_0P01 = 0.05


def centres(lo, hi, n):
    return [lo + (i + 0.5) * (hi - lo) / n for i in range(n)]


#: the box of the region grid. Fixed here (not read from lagrange_family.REGION): the grid was run
#: with e from 0.05 and its result moved the lower limit of the family's region to e = 0.10.
GRID_BOX = {"beta": (0.08, 1.25), "e": (0.05, 0.60), "log10_q": (-1.5, 0.0)}


def region_points():
    R = GRID_BOX
    bs = centres(*R["beta"], N_B)
    es = centres(*R["e"], N_E)
    qs = [10.0 ** x for x in centres(*R["log10_q"], N_Q)]
    return [(b, q, e) for e in es for b in bs for q in qs]


def small_e_points():
    return [(b, q, e) for e in SMALL_E for b in SMALL_B for q in SMALL_Q]


_ESS = {}


def essential_angles(beta, e):
    """Folded angles (turns, in [0, 1/2]) of the unit-modulus eigenvalues of the essential
    monodromy matrix, and the largest eigenvalue modulus. Reference calculation, (beta, e) only."""
    if "mod" not in _ESS:
        spec = importlib.util.spec_from_file_location("bench_generators", L.ROOT / "data" / "benchmarks" / "generators.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _ESS["mod"] = mod
    ev = np.linalg.eigvals(_ESS["mod"].lagrange_essential_matrix(beta, e))
    mu = float(np.abs(ev).max())
    ang = sorted(abs(float(np.angle(z))) / (2 * math.pi) for z in ev if z.imag > 0 and abs(abs(z) - 1.0) < 1e-6)
    return ang, mu


def work(item):
    cfg, (b, q, e) = item["cfg"], item["p"]
    rec = lf.record(b, q, e, rid=item["id"])
    L.guard_not_test(rec["id"])
    t0 = time.process_time()
    out = {"id": rec["id"], "grid": item["grid"], "beta": b, "q": q, "e": e, "masses": rec["masses"]}
    try:
        p = L.prepare(rec, cfg)
        if p.get("status") != "ok":
            raise RuntimeError("prep: " + str(p.get("error")))
        lab, labp, tw, orb = p["label_record"], p["label"], p["twist"], p["orb"]
        un = tw.get("unreliable") or {}
        out.update({
            "verdict": lab.get("verdict"), "margin": lab.get("margin"), "margin_err": lab.get("margin_err"),
            "decided_by": lab.get("decided_by"), "label_angles": lab.get("angles_turns"), "lam_max": lab.get("lam_max"),
            "label_rho": lab.get("rho"), "verdict_prep_state": labp.get("verdict"),
            "closure": p["refine"]["closure_catalogue"], "refine_attempted": p["refine"]["attempted"],
            "twist_status": tw.get("status"), "twist_first_pass": tw.get("first_pass_status"), "twist_error": tw.get("error"),
            "omega": tw.get("omega") or un.get("omega"), "sigma": tw.get("sigma") or un.get("sigma"),
            "tau_hat": tw.get("tau_hat") or un.get("tau_hat"), "det_tau_hat": tw.get("det_tau_hat") or un.get("det_tau_hat"),
            "tau_err_rel": tw.get("tau_err_rel") or un.get("tau_err_rel"), "tau_cond_inv": tw.get("tau_cond_inv") or un.get("tau_cond_inv"),
            "delta4": tw.get("delta4"), "delta4_k": tw.get("delta4_k"), "delta_by_order": tw.get("delta_by_order"),
            "h3_max": tw.get("h3_max") or un.get("h3_max"), "action_unit": tw.get("action_unit") or un.get("action_unit"),
            "S2": (p.get("scores") or {}).get("S2_twist_reach"),
            "ell": orb["ell"], "u": orb["u"], "d_min_over_r_max": orb["d_min"] / orb["r_max"],
            "steps_per_period": orb["steps_per_period"], "samples_per_period": orb["samples_per_period"],
            "rigid": orb["rigid"], "energy": orb["energy"], "cpu_prep": p["cpu_prep"], "cpu_twist": p["cpu_twist"],
        })
        # closed-form checks of the generator
        g = rec["given"]
        out["energy_rel_err"] = abs(orb["energy"] / g["energy_closed_form"] - 1.0)
        out["angmom_rel_err"] = abs(orb["angular_momentum"][0] / g["angular_momentum_closed_form"] - 1.0)
        out["closure_prepare_orbit"] = orb["closure"]
        # reference angles
        ref, mu_ref = essential_angles(b, e)
        out["ref_angles"], out["ref_mu"] = ref, mu_ref
        mine = out["omega"]
        if mine is None and out["label_angles"]:
            mine = sorted(min(a % 1.0, 1.0 - a % 1.0) for a in out["label_angles"])
        out["angle_diff_from_ref"] = (float(max(abs(a - r) for a, r in zip(sorted(mine), ref)))
                                      if mine is not None and len(ref) == 2 and len(mine) == 2 else None)
        out["ref_says_stable"] = bool(len(ref) == 2 and mu_ref < 1.0 + 1e-6)
        ra = lf.routh_angles(b)
        out["routh_angles"] = list(ra) if ra else None
        # scope and K
        K, m = 1, (0, 0)
        if tw.get("status") == "ok":
            pr = L.primitive_of(p)
            K, m = int(pr["prim_mult"]), (int(pr["m_1"]), int(pr["m_2"]))
            out["K"] = K
            out["mismatch_min_K2_to_6"] = float(min(pr[f"mismatch_K{k}"] for k in range(2, 7)))
        out["scope"] = L.scope_of(p, K, m)
        # normal space and the sampler's level correction
        x0 = np.asarray(orb["state0"], dtype=float)
        out["normal_dim_at_start"] = int(nb.normal_basis(x0, orb["masses"], 2, orb["ell"], orb["u"]).shape[1])
        sh = {}
        for j, rho in enumerate(SHIFT_RHOS):
            v = [nb.sample_neighbour(orb, rho, 100 + j, k)[1] for k in range(N_SHIFT)]
            sh["%g" % rho] = {"median": float(np.median([i["level_shift"] for i in v])),
                              "max": float(max(i["level_shift"] for i in v)),
                              "max_iterations": int(max(i["level_iterations"] for i in v)),
                              "max_residual": float(max(i["level_residual"] for i in v)),
                              "normal_dim": int(v[0]["normal_dim"])}
        out["level_shift"] = sh
        out["status"] = "ok"
    except Exception as exc:  # noqa: BLE001
        out["status"] = "error"
        out["error"] = repr(exc)[:400]
    out["cpu"] = time.process_time() - t0
    return L.nf.jsonable(out)


def q(x, qs=(0.0, 0.05, 0.25, 0.5, 0.75, 0.95, 1.0)):
    x = np.asarray([v for v in x if v is not None and np.isfinite(v)], dtype=float)
    return None if x.size == 0 else {"n": int(x.size), **{"q%02d" % round(100 * a): float(np.quantile(x, a)) for a in qs}}


def folded(r):
    """The two stability angles of a grid row folded into [0, 1/2], sorted: the stored twist angles,
    or the labeller's angles when the twist code gave none."""
    a = r.get("omega") or r.get("label_angles")
    return sorted(min(x % 1.0, 1.0 - x % 1.0) for x in a) if a and len(a) == 2 else None


def summarise(rows):
    S = {"status": L.BANNER, "n_points": len(rows), "errors": [r["id"] for r in rows if r["status"] != "ok"]}
    ok = [r for r in rows if r["status"] == "ok"]
    reg = [r for r in ok if r["grid"] == "region"]
    sm = [r for r in ok if r["grid"] == "small_e"]
    # ---- generator and pipeline checks over every grid point
    S["checks_all_points"] = {
        "closure_after_one_period": q([r["closure"] for r in ok]),
        "energy_rel_err_vs_closed_form": q([r["energy_rel_err"] for r in ok]),
        "angular_momentum_rel_err_vs_closed_form": q([r["angmom_rel_err"] for r in ok]),
        "refinement_attempted": int(sum(bool(r["refine_attempted"]) for r in ok)),
        "angle_diff_from_essential_system": q([r["angle_diff_from_ref"] for r in ok if r["verdict"] == "stable" and r["e"] >= 1e-3]),
        "verdict_vs_essential_system": {
            "stable_both": int(sum(r["verdict"] == "stable" and r["ref_says_stable"] for r in ok)),
            "unstable_both": int(sum(r["verdict"] == "unstable" and not r["ref_says_stable"] for r in ok)),
            "stable_here_unstable_ref": [r["id"] for r in ok if r["verdict"] == "stable" and not r["ref_says_stable"]],
            "unstable_here_stable_ref": [r["id"] for r in ok if r["verdict"] == "unstable" and r["ref_says_stable"]],
            "undecided": [r["id"] for r in ok if r["verdict"] not in ("stable", "unstable")]},
    }

    # ---- (i) small e
    tab = []
    for e in SMALL_E:
        rs = [r for r in sm if abs(r["e"] - e) < 1e-12]
        st = [r for r in rs if r["verdict"] == "stable"]
        tab.append({
            "e": e, "n": len(rs),
            "verdicts": {v: sum(r["verdict"] == v for r in rs) for v in ("stable", "unstable", "undecided", "error")},
            "twist_status": {s: sum(r["twist_status"] == s for r in rs) for s in sorted({str(r["twist_status"]) for r in rs})},
            "normal_dim_at_start": sorted({r["normal_dim_at_start"] for r in rs}),
            "rigid_flag": int(sum(bool(r["rigid"]) for r in rs)),
            "tau_err_rel_max": max((r["tau_err_rel"] for r in rs if r["tau_err_rel"] is not None), default=None),
            "angle_diff_from_routh_max": max((max(abs(a - b) for a, b in zip(folded(r), r["routh_angles"]))
                                              for r in st if folded(r) and r["routh_angles"]), default=None),
            "angle_diff_from_essential_max": max((r["angle_diff_from_ref"] for r in st if r["angle_diff_from_ref"] is not None), default=None),
            "mismatch_min_K2_to_6": min((r["mismatch_min_K2_to_6"] for r in rs if r.get("mismatch_min_K2_to_6") is not None), default=None),
            "K_values": sorted({r["K"] for r in rs if r.get("K") is not None}),
            "level_shift_median_max_over_points": {k: max(r["level_shift"][k]["median"] for r in rs) for k in ("0.003", "0.01", "0.03", "0.1")},
            "level_normal_dim": sorted({r["level_shift"]["0.01"]["normal_dim"] for r in rs}),
        })
    for t in tab:
        t["angle_diff_from_routh_over_e_squared"] = (t["angle_diff_from_routh_max"] / t["e"] ** 2
                                                     if t["angle_diff_from_routh_max"] is not None else None)
    S["i_small_e"] = tab
    S["i_twist_errors_of_the_scan"] = {k: int(c) for k, c in zip(*np.unique(
        [str(r.get("twist_error")) for r in sm if r["twist_status"] == "failed"], return_counts=True))}
    okrow = [t for t in tab if t["verdicts"]["stable"] + t["verdicts"]["unstable"] == t["n"]
             and all(k == "ok" or k.startswith("not_attempted") for k, v in t["twist_status"].items() if v)]
    S["i_smallest_e_with_every_label_decided_and_every_twist_ok"] = min((t["e"] for t in okrow), default=None)
    lim = [t["e"] for t in tab if t["level_shift_median_max_over_points"]["0.01"] <= CATALOGUE_SHIFT_AT_0P01]
    S["i_smallest_e_with_level_shift_at_rho_0p01_within_catalogue_value"] = {
        "catalogue_value": CATALOGUE_SHIFT_AT_0P01, "source": "experiments/050_o3_dev/README.md, section on the draw",
        "e": min(lim) if lim else None}

    # ---- region grid: (ii) to (iv) and the expected counts
    def block(rs, name):
        n = len(rs)
        st = [r for r in rs if r["verdict"] == "stable"]
        insc = [r for r in st if r["scope"]["in_scope"]]
        B = {"what": name, "n_points": n,
             "verdicts": {v: sum(r["verdict"] == v for r in rs) for v in ("stable", "unstable", "undecided")},
             "share_linearly_stable": len(st) / n if n else None,
             "stable_twist_status": {s: sum(r["twist_status"] == s for r in st) for s in sorted({str(r["twist_status"]) for r in st})},
             "stable_out_of_scope_reasons": {
                 "twist_not_ok": sum(not r["scope"]["twist_ok"] for r in st),
                 "angle_within_0.003_of_0_or_half": sum(r["scope"]["away_from_0_and_half"] is False for r in st),
                 "fewer_than_20_turns_only": sum(bool(r["scope"]["short_horizon_only"]) for r in st),
                 "fewer_than_20_turns": sum(r["scope"]["enough_turns"] is False for r in st),
                 "on_a_line_exactly": sum(r["scope"]["on_a_line"] is True for r in st)},
             "n_in_scope": len(insc), "share_in_scope": len(insc) / n if n else None,
             "share_linearly_unstable": sum(r["verdict"] == "unstable" for r in rs) / n if n else None}
        if insc:
            B["in_scope"] = {
                "K_values": sorted({r.get("K") for r in insc}),
                "mismatch_min_K2_to_6": q([r["mismatch_min_K2_to_6"] for r in insc]),
                "omega_1": q([r["omega"][0] for r in insc]), "omega_2": q([r["omega"][1] for r in insc]),
                "half_minus_omega_2": q([0.5 - r["omega"][1] for r in insc]),
                "turns_of_slow_angle_in_2000_periods": q([min(r["scope"]["turns"]) for r in insc]),
                "share_with_fewer_than_100_turns": float(np.mean([min(r["scope"]["turns"]) < 100 for r in insc])),
                "distance_to_nearest_line_order_le_4": q([r["delta4"] for r in insc]),
                "nearest_line_k": {str(k): c for k, c in zip(*np.unique([str(r["delta4_k"]) for r in insc], return_counts=True))},
                "distance_by_order_1_to_4": {str(o + 1): q([r["delta_by_order"][o] for r in insc]) for o in range(4)},
                "krein_signs": {str(k): int(c) for k, c in zip(*np.unique([str(r["sigma"]) for r in insc], return_counts=True))},
                "abs_det_tau_hat": q([abs(r["det_tau_hat"]) for r in insc]),
                "det_tau_hat_sign": {"positive": sum(r["det_tau_hat"] > 0 for r in insc), "negative": sum(r["det_tau_hat"] < 0 for r in insc)},
                "tau_cond_inv_S5": q([r["tau_cond_inv"] for r in insc]),
                "tau_err_rel": q([r["tau_err_rel"] for r in insc]),
                "max_abs_tau_hat": q([float(np.abs(np.array(r["tau_hat"])).max()) for r in insc]),
                "steps_per_period": q([r["steps_per_period"] for r in insc]),
                "samples_per_period": sorted({r["samples_per_period"] for r in insc}),
                "ell": q([r["ell"] for r in insc]), "smallest_mass": q([min(r["masses"]) for r in insc]),
                "level_shift_median": {k: q([r["level_shift"][k]["median"] for r in insc]) for k in ("0.003", "0.01", "0.03", "0.1")},
                "cpu_prep_seconds": q([r["cpu_prep"] for r in insc]),
            }
        return B

    un = [r for r in reg if r["e"] >= 0.10 and r["verdict"] == "unstable"]
    S["linearly_unstable_region_points_e_ge_0p10"] = {
        "n": len(un), "largest_multiplier_modulus": q([r["lam_max"] for r in un]),
        "n_weakly_unstable_growth_below_3_in_2000_periods": int(sum(r["lam_max"] ** 2000 <= 3.0 if r["lam_max"] < 1.001 else False for r in un))}
    S["region_e_0p05_to_0p60"] = block(reg, "all 792 region points (e from 0.05 to 0.60)")
    S["region_e_0p10_to_0p60"] = block([r for r in reg if r["e"] >= 0.10], "the 720 region points with e >= 0.10")
    S["by_e_row"] = [{"e": e, **{k: v for k, v in block([r for r in reg if abs(r["e"] - e) < 1e-9], "row").items()
                                 if k in ("n_points", "verdicts", "n_in_scope", "stable_out_of_scope_reasons")},
                      "beta_of_in_scope_min_max": (lambda bb: [min(bb), max(bb)] if bb else None)(
                          [r["beta"] for r in reg if abs(r["e"] - e) < 1e-9 and r["scope"]["in_scope"]]),
                      "level_shift_median_at_0.01": q([r["level_shift"]["0.01"]["median"] for r in reg if abs(r["e"] - e) < 1e-9], (0.5, 1.0)),
                      "level_shift_median_at_0.03": q([r["level_shift"]["0.03"]["median"] for r in reg if abs(r["e"] - e) < 1e-9], (0.5, 1.0))}
                     for e in sorted({r["e"] for r in reg})]
    return S


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    w = L.workers(a.workers)
    print(L.BANNER, flush=True)
    cfg, sha = L.frozen_config()
    pts = [("region", p) for p in region_points()] + [("small_e", p) for p in small_e_points()]
    print("smallest distance (unit box) between a test candidate and a pilot member / a grid point:",
          lf.check_disjoint([p for g, p in pts if g == "region"]), flush=True)
    items = [{"id": "lag111-G-%s-b%.5f-q%.5f-e%.7f" % (g, *p), "grid": g, "p": p, "cfg": cfg} for g, p in pts]
    t0 = time.time()
    info = L.jobs.run(work, items, L.OUT / "grid.jsonl", workers=w, log_every=100)
    rows = L.read_jsonl(L.OUT / "grid.jsonl")
    want = {i["id"] for i in items}
    rows = [r for r in rows if r["id"] in want]
    S = summarise(rows)
    S["frozen_config_sha256"] = sha
    S["job"] = info
    S["cpu_seconds_total"] = float(sum(r.get("cpu", 0.0) for r in rows))
    S["wall_seconds_this_start"] = time.time() - t0
    L.write_json(L.OUT / "grid_summary.json", S)
    print("grid points:", len(rows), "errors:", len(S["errors"]), "CPU seconds:", round(S["cpu_seconds_total"]))
    print("(i) smallest e of the scan with every label decided and every twist ok:",
          S["i_smallest_e_with_every_label_decided_and_every_twist_ok"])
    print("(i) smallest e with level shift at rho = 0.01 within the catalogue value:",
          S["i_smallest_e_with_level_shift_at_rho_0p01_within_catalogue_value"])
    for key in ("region_e_0p05_to_0p60", "region_e_0p10_to_0p60"):
        B = S[key]
        print(key, "points", B["n_points"], "verdicts", B["verdicts"], "in scope", B["n_in_scope"],
              "share %.3f" % B["share_in_scope"], "reasons", B["stable_out_of_scope_reasons"])


if __name__ == "__main__":
    main()
