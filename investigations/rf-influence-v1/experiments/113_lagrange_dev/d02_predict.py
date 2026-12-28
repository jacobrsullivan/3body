"""Experiment 113, step 2: candidate radii of every development orbit, written and hashed BEFORE
any neighbour run of this experiment (the order of operations of round 3).

DEVELOPMENT PHASE. For each kept draw of d01_draw.py: the scope condition of round 3, the
candidate radii of results/106_refine_judge/frozen_candidates.md (l_lib.predict of experiment 111,
unchanged: rho_geo, rho_S2, rho_cov x 0.637, rho_self, two readings of rho_geo), the pair or
lines that give each candidate its value, and mu (largest multiplier modulus of the reduced
monodromy matrix, needed by label v2). The 8 pilot orbits are predicted again with the same
calls and compared with the stored pilot_predictions.json of experiment 111.

Run from the campaign folder (one process, about 20 seconds):
    .env/bin/python -B experiments/113_lagrange_dev/d02_predict.py
Writes results/113_lagrange_dev/dev_predictions.json, dev_predictions.sha256, dev_mu.json.
Refuses to overwrite the predictions once a neighbour result of this experiment exists.
"""
from __future__ import annotations

import json
import time

import d_lib as D
from d_lib import L, np


def one(p):
    import candidates as C
    import label_v2 as V2
    D.guard_not_reserved(p["id"])
    lab, tw = p["label_record"], p.get("twist") or {}
    ctx = V2.orbit_context(p["orb"])
    row = {"id": p["id"], **p["dev"], "masses": p["orb"]["masses"], "verdict": lab["verdict"], "margin": lab["margin"],
           "margin_err": lab["margin_err"], "decided_by": lab["decided_by"], "mu": ctx["mu"], "normal_dim": ctx["normal_dim"],
           "twist_status": tw.get("status"), "ell": p["orb"]["ell"], "u": p["orb"]["u"],
           "steps_per_period": p["orb"]["steps_per_period"], "samples_per_period": p["orb"]["samples_per_period"]}
    if lab["verdict"] != "stable" or tw.get("status") != "ok":
        row["scope"] = L.scope_of(p)
        row["prediction"] = {"status": "not regular at any rung (linearly unstable)" if lab["verdict"] == "unstable" else "abstain"}
        return row
    pr = L.predict(p)
    row["scope"] = L.scope_of(p, pr["K"], pr["m"])
    om, sg = tw["omega"], [int(s) for s in tw["sigma"]]
    tau, U = np.asarray(tw["tau"], dtype=float), float(tw["action_unit"])
    s2self, pair_self = C.twist_reach(om, sg, tau, U, True)
    pr["S2_self"], pr["S2_self_pair_k1_k2_k0_mode"] = s2self, list(pair_self) if pair_self else None
    row["prediction"] = pr
    for k in ("omega", "sigma", "tau", "tau_hat", "det_tau_hat", "tau_err_rel", "tau_err_abs", "tau_tol_diff", "tau_asym",
              "re_d_max", "tau_cond_inv", "action_unit", "delta4", "delta4_k", "h2_max", "h3_max", "cond_V", "tau_eig"):
        row[k] = tw.get(k)
    row["scores_round1"] = p.get("scores")
    return row


def main():
    print(D.BANNER, flush=True)
    if D.read_jsonl(D.OUT / "dev_neighbours.jsonl"):
        raise SystemExit("REFUSED: neighbour results exist; the predictions are not written again after a neighbour run")
    t0 = time.time()
    prep = D.all_prep()
    rows = [one(p) for p in prep.values()]
    # the pilot orbits against the stored predictions of experiment 111
    stored = {o["id"]: o for o in json.loads((D.OUT111 / "pilot_predictions.json").read_text())["orbits"]}
    worst = 0.0
    for r in rows:
        s = stored.get(r["id"])
        if s and s["prediction"].get("status") == "ok":
            for k in ("rho_geo", "rho_S2", "rho_cov_c", "rho_self"):
                worst = max(worst, abs(r["prediction"][k] / s["prediction"][k] - 1.0))
    f = D.OUT / "dev_predictions.json"
    D.write_json(f, {"status": D.BANNER, "note": "written before any neighbour run of experiment 113; the pilot orbits of "
                     "experiment 111 had been measured before (16 neighbours per rung) and their radii were known",
                     "horizon_periods": D.HORIZON, "imported_files_sha256": D.imported_files_sha(),
                     "pilot_radii_largest_relative_difference_from_stored_111": worst, "orbits": rows})
    h = D.sha256_file(f)
    (D.OUT / "dev_predictions.sha256").write_text(f"{h}  dev_predictions.json  written {time.strftime('%Y-%m-%d %H:%M:%S %Z')}\n")
    D.write_json(D.OUT / "dev_mu.json", {r["id"]: r["mu"] for r in rows})
    print("dev_predictions.json SHA-256", h)
    print("pilot radii against the stored predictions of experiment 111: largest relative difference %.2e" % worst)
    print("%-12s %6s %6s %6s %-8s %-5s %-17s %-8s %9s %9s %9s %9s" % (
        "id", "beta", "q", "e", "verdict", "scope", "omega", "sigma", "rho_geo", "rho_S2", "cov_c", "self"))
    for r in rows:
        pr = r["prediction"]
        ok = pr.get("status") == "ok"
        g = (lambda k: "%9.3g" % pr[k]) if ok else (lambda k: "%9s" % "-")
        print("%-12s %6.4f %6.4f %6.4f %-8s %-5s %-17s %-8s %s %s %s %s" % (
            r["id"], r["beta"], r["q"], r["e"], r["verdict"], "in" if r["scope"]["in_scope"] else "out",
            "-" if not r.get("omega") else "%.4f, %.4f" % tuple(r["omega"]), str(r.get("sigma")), g("rho_geo"), g("rho_S2"),
            g("rho_cov_c"), g("rho_self")))
    n_in = sum(r["scope"]["in_scope"] for r in rows)
    print("in scope: %d of %d; seconds %.0f" % (n_in, len(rows), time.time() - t0))


if __name__ == "__main__":
    main()
