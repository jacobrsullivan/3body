"""Experiment 111, step 3: preparation and predictions of the 8 pilot orbits, written and hashed
BEFORE any neighbour run (a rehearsal of the order of operations of round 3).

DEVELOPMENT PHASE. The 8 orbits of lagrange_family.pilot_list() are SEEN from here on and are
excluded from any test. Nothing is computed on a test candidate.

Per pilot orbit:
  1. generator checks: closure after one period by integration, and the state at five other
     times against the closed form (Kepler's equation); energy and angular momentum against
     their closed forms;
  2. the frozen preparation (l_lib.prepare: labeller A at rung 0, twist, orbit scales);
  3. the scope condition of round 3 at 2,000 periods;
  4. every candidate radius of results/106_refine_judge/frozen_candidates.md except a L^b
     (l_lib.predict: rho_geo = P, rho_S2 = C1, rho_cov x 0.637, rho_self, two readings of P);
  5. mu, the largest multiplier modulus of the reduced monodromy matrix (label v2 needs it).

Run from the campaign folder (about 20 seconds, one process):
    .env/bin/python experiments/111_lagrange_rehearsal/l03_pilot_prepare.py
Writes results/111_lagrange_rehearsal/pilot_prep.jsonl, pilot_predictions.json and
pilot_predictions.sha256 (the SHA-256 of the predictions file with the time it was written).
Refuses to overwrite the predictions once a neighbour result exists.
"""
from __future__ import annotations

import time

import l_lib as L
from l_lib import dyn, lf, np


def generator_checks(rec):
    masses, e = rec["masses"], rec["given"]["eccentricity"]
    s0 = dyn.flatten(rec["q0"], rec["v0"])
    T = rec["period"]
    fr = np.array([0.137, 0.25, 0.5, 0.731, 0.9, 1.0])
    arr = dyn.propagate(s0, masses, T, 2, grid=np.concatenate([[0.0], fr * T]))[1:]
    err = []
    for f, x in zip(fr, arr):
        q, v = lf.state_at(masses, e, f * T)
        err.append(float(np.abs(np.concatenate([q.ravel(), v.ravel()]) - x).max()))
    return {"closure_after_one_period": float(np.abs(arr[-1] - s0).max()),
            "max_abs_difference_from_closed_form_at_fractions": dict(zip(["%g" % f for f in fr], err)),
            "energy_rel_err": abs(dyn.energy(s0, masses, 2) / rec["given"]["energy_closed_form"] - 1.0),
            # rfi.dynamics.angular_momentum returns (0, 0, L_z) for a planar state: the LAST component.
            # The run of 26 December 2026 read component 0, so the stored pilot_predictions.json
            # and pilot_prep.jsonl hold the wrong value 1.0 in this one field; they were hashed before
            # the neighbour runs and are kept as written. The corrected values are in
            # pilot_summary.json (key angular_momentum_rel_err_corrected) and README.md section 3.
            "angular_momentum_rel_err": abs(float(np.ravel(dyn.angular_momentum(s0, masses, 2))[-1])
                                            / rec["given"]["angular_momentum_closed_form"] - 1.0)}


def main():
    import label_v2 as V2
    print(L.BANNER, flush=True)
    if L.read_jsonl(L.OUT / "pilot_neighbours.jsonl"):
        raise SystemExit("REFUSED: neighbour results exist; the predictions are not written again after a neighbour run")
    cfg, sha = L.frozen_config()
    t0 = time.time()
    rows, preds = [], []
    for (pool_i, b, q, e), rec in zip(lf.pilot_params(), lf.pilot_list()):
        chk = generator_checks(rec)
        p = L.prepare(rec, cfg)
        if p.get("status") != "ok":
            raise SystemExit(f"preparation failed for {rec['id']}: {p.get('error')}")
        pr = L.predict(p)
        K, m = (pr["K"], pr["m"]) if pr["status"] == "ok" else (1, (0, 0))
        sc = L.scope_of(p, K, m)
        ctx = V2.orbit_context(p["orb"])
        p["mu"] = ctx["mu"]
        p["pilot"] = {"pool_draw": pool_i, "beta": b, "q": q, "e": e}
        p["generator_checks"] = chk
        rows.append(p)
        tw, lab = p["twist"], p["label_record"]
        preds.append({"id": rec["id"], "beta": b, "q": q, "e": e, "masses": rec["masses"],
                      "verdict": lab["verdict"], "margin": lab["margin"], "margin_err": lab["margin_err"],
                      "decided_by": lab["decided_by"], "mu": ctx["mu"], "normal_dim": ctx["normal_dim"],
                      "twist_status": tw.get("status"), "omega": tw.get("omega"), "sigma": tw.get("sigma"),
                      "tau_hat": tw.get("tau_hat"), "det_tau_hat": tw.get("det_tau_hat"), "tau_err_rel": tw.get("tau_err_rel"),
                      "tau_cond_inv": tw.get("tau_cond_inv"), "action_unit_U": tw.get("action_unit"),
                      "delta4": tw.get("delta4"), "delta4_k": tw.get("delta4_k"),
                      "routh_angles_e0": lf.routh_angles(b), "scope": sc, "prediction": pr,
                      "ell": p["orb"]["ell"], "u": p["orb"]["u"], "steps_per_period": p["orb"]["steps_per_period"],
                      "samples_per_period": p["orb"]["samples_per_period"], "generator_checks": chk,
                      "cpu_prep": p["cpu_prep"]})
    (L.OUT).mkdir(parents=True, exist_ok=True)
    with (L.OUT / "pilot_prep.jsonl").open("w") as fh:
        import json
        for p in rows:
            fh.write(json.dumps(L.nf.jsonable(p), default=str) + "\n")
    f = L.OUT / "pilot_predictions.json"
    L.write_json(f, {"status": L.BANNER, "note": "written before any neighbour run of the pilot; the 8 pilot orbits are SEEN and excluded from any test",
                     "frozen_config_sha256": sha, "horizon_periods": L.HORIZON, "orbits": preds})
    h = L.sha256_file(f)
    (L.OUT / "pilot_predictions.sha256").write_text(f"{h}  pilot_predictions.json  written {time.strftime('%Y-%m-%d %H:%M:%S %Z')}\n")
    print("pilot_predictions.json SHA-256", h)
    print("%-11s %6s %6s %6s %-9s %-5s %-8s %-18s %-8s %9s %9s %9s %9s  K" % (
        "id", "beta", "q", "e", "verdict", "scope", "twist", "omega", "sigma", "P=rho_geo", "C1=rho_S2", "cov_c", "self"))
    for r in preds:
        pr = r["prediction"]
        g = (lambda k: "%9.3g" % pr[k]) if pr["status"] == "ok" else (lambda k: "%9s" % "-")
        print("%-11s %6.4f %6.4f %6.4f %-9s %-5s %-8s %-18s %-8s %s %s %s %s  %s" % (
            r["id"], r["beta"], r["q"], r["e"], r["verdict"], "in" if r["scope"]["in_scope"] else "out", str(r["twist_status"])[:8],
            "-" if not r["omega"] else "%.4f, %.4f" % tuple(r["omega"]), str(r["sigma"]), g("rho_geo"), g("rho_S2"),
            g("rho_cov_c"), g("rho_self"), pr.get("K", "-")))
    print("largest closure after one period %.2e; largest difference from the closed form %.2e; seconds %.0f" % (
        max(r["generator_checks"]["closure_after_one_period"] for r in preds),
        max(max(r["generator_checks"]["max_abs_difference_from_closed_form_at_fractions"].values()) for r in preds),
        time.time() - t0))


if __name__ == "__main__":
    main()
