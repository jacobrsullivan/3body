"""Experiment 114, step 3: blind preparation of the 6 pilot orbits.

DEVELOPMENT PHASE, BLIND. The 6 orbits of unseen_family.pilot_list() are SEEN from here on and
are excluded from any test. Nothing is computed on a test candidate. No prediction of a radius
is computed: per pilot orbit this script stores the generator's record, the frozen preparation
with the score functions switched off (u_lib.prepare_blind: labeller A at rung 0, twist status,
stability angles, Krein signs, orbit scales), K (g06_primitive.work), the scope condition of
round 3 at 2,000 periods, and mu (the largest multiplier modulus, needed by outcome label v2).

Run from the campaign folder (about 5 seconds, one process):
    .env/bin/python -B experiments/114_unseen_family/u03_pilot_prepare.py
Writes results/114_unseen_family/pilot_prep.jsonl and pilot_scope.json. Refuses to overwrite
them once a neighbour result exists.
"""
from __future__ import annotations

import json
import time

import u_lib as U
from u_lib import uf


def main():
    print(U.BANNER, flush=True)
    if U.read_jsonl(U.OUT / "pilot_neighbours.jsonl"):
        raise SystemExit("REFUSED: neighbour results exist; the preparation is not written again after a neighbour run")
    cfg, sha = U.frozen_config()
    t0 = time.time()
    rows, scope = [], []
    for (pool_i, a, b, x), rec in zip(uf.pilot_params(), uf.pilot_list()):
        p = U.prepare_blind(rec, cfg)
        if p.get("status") != "ok":
            raise SystemExit(f"preparation failed for {rec['id']}: {p.get('error')}")
        K, m, mis = 1, (0, 0), None
        if U.angles_of(p) is not None and (p["twist"].get("sigma") or (p["twist"].get("unreliable") or {}).get("sigma")):
            pr = U.primitive_of(p)
            K, m, mis = pr["K"], tuple(pr["m"]), pr["mismatch_at_T_over_K"]
        sc = U.scope_of(p, K, m)
        ctx = U.label_context(p["orb"])
        p["mu"] = ctx["mu"]
        p["pilot"] = {"pool_draw": pool_i, "q_in": a, "q_out": b, "X": x}
        p["K"], p["m"], p["scope"] = K, list(m), sc
        rows.append(p)
        tw, lab, ref = p["twist"], p["label_record"], rec["given"]["refinement"]
        scope.append({"id": rec["id"], "pool_draw": pool_i, "q_in": a, "q_out": b, "X": x, "masses": rec["masses"],
                      "period": rec["period"], "relative_rotation": rec["relative_rotation"],
                      "closure_full_period": ref["closure_full_period"], "newton_iters": ref["iters"],
                      "min_outer_over_inner_distance": ref["identity"]["min_outer_over_inner_distance"],
                      "verdict": lab["verdict"], "margin": lab["margin"], "margin_err": lab["margin_err"],
                      "decided_by": lab["decided_by"], "lam_max": lab.get("lam_max"), "mu": ctx["mu"],
                      "normal_dim": ctx["normal_dim"], "twist_status": tw.get("status"), "omega": U.angles_of(p),
                      "sigma": tw.get("sigma"), "tau_err_rel": tw.get("tau_err_rel"), "delta4": tw.get("delta4"),
                      "delta4_k": tw.get("delta4_k"), "K": K, "m": list(m), "mismatch_at_T_over_K": mis, "scope": sc,
                      "ell": p["orb"]["ell"], "u": p["orb"]["u"], "steps_per_period": p["orb"]["steps_per_period"],
                      "samples_per_period": p["orb"]["samples_per_period"], "cpu_prep": p["cpu_prep"]})
    U.OUT.mkdir(parents=True, exist_ok=True)
    with (U.OUT / "pilot_prep.jsonl").open("w") as fh:
        for p in rows:
            fh.write(json.dumps(U.nf.jsonable(p), default=str) + "\n")
    U.write_json(U.OUT / "pilot_scope.json", {
        "status": U.BANNER, "note": "the 6 pilot orbits are SEEN and excluded from any test; no prediction of a radius is in this file",
        "frozen_config_sha256": sha, "horizon_periods": U.HORIZON, "orbits": scope})
    print("%-11s %6s %6s %6s %-9s %9s %-5s %-6s %-17s %-8s %2s %8s" % (
        "id", "q_in", "q_out", "X", "verdict", "mu", "scope", "twist", "angles", "Krein", "K", "closure"))
    for r in scope:
        print("%-11s %6.4f %6.4f %6.4f %-9s %9.6f %-5s %-6s %-17s %-8s %2d %8.1e" % (
            r["id"], r["q_in"], r["q_out"], r["X"], r["verdict"], r["mu"], "in" if r["scope"]["in_scope"] else "out",
            str(r["twist_status"])[:6], "-" if not r["omega"] else "%.4f, %.4f" % tuple(r["omega"]), str(r["sigma"]), r["K"],
            r["closure_full_period"]))
    print("seconds %.0f" % (time.time() - t0))


if __name__ == "__main__":
    main()
