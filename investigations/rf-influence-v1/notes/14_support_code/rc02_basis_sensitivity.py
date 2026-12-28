"""DEVELOPMENT PHASE. Red-team check (label redteam-code, 26 December 2026): how far the primary P
of the PIPELINE'S OWN CODE moves when (c) the starting state of the record is changed in its last
digits, (b) the basis of the reduced normal space is turned by an arbitrary rotation at every
phase, (a) it is turned by one rotation at all phases. Development orbits of the rehearsal only;
nothing here is a test result.

Reason for the check: rfi.neighbourhood.normal_basis takes the basis from the null space of a
singular value decomposition. The four basis vectors span a space that is well defined, but which
four vectors come back is decided by rounding. rho_geo and E_perp use 128 FIXED directions in the
coordinates of that basis, so they depend on which basis comes back.

Usage (from the campaign folder; about 53 s, one process):
    .env/bin/python -B notes/14_support_code/rc02_basis_sensitivity.py <out.json>
"""
import json
import math
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments" / "110_round3_test"))
sys.dont_write_bytecode = True
import r3_lib as RL  # noqa: E402,F401
import r3_predict as P  # noqa: E402
import r3_candidates as C  # noqa: E402
import r3_caps as CAP  # noqa: E402
from rfi import neighbourhood as nb  # noqa: E402

REH = ROOT / "results/110_round3_test/rehearsal_dev_v2"
ORIGINAL_BASIS = nb.normal_basis


def radii(orb, tw, K, m):
    omega, sigma = [float(v) for v in tw["omega"]], [int(s) for s in tw["sigma"]]
    tau, U = np.asarray(tw["tau"], float), float(tw["action_unit"])
    mp = P.mode_projections(orb, omega, with_shape=True)
    rg = C.rho_geo(omega, sigma, tau, U, mp["c"], mp["w"], K, m)
    e, _ = CAP.e_perp_checked(mp["c"], mp["w"], mp["shape"], mp["eig_miss"], rigid=bool(orb.get("rigid")), omega=omega)
    return {"rho_geo": rg, "E_perp": e, "P": CAP.primary(rg, e, math.nan, "PE"), "kappa_exact": mp["kappa_1"] + mp["kappa_2"],
            "rho_S2": C.rho_S2(omega, sigma, tau, U, mp["kappa_1"] + mp["kappa_2"])}


def random_rotation(rng):
    q, r = np.linalg.qr(rng.standard_normal((4, 4)))
    return q * np.sign(np.diag(r))[None, :]


def main():
    import pandas as pd
    res = {"status": "DEVELOPMENT PHASE: development orbits of the rehearsal; nothing here is a test result", "orbits": {}}
    n_rep = 6
    for s in ("dev_opened", "dev_R4", "dev_R3", "dev_L", "dev_H"):
        rows = {json.loads(line)["id"]: json.loads(line) for line in open(REH / s / "prep.jsonl")}
        pred = pd.read_csv(REH / s / "predictions.csv")
        pred = pred[(pred["linearly_stable"] == 1) & (pred["twist_status"] == "ok")]
        if s == "dev_L":
            pred = pred[pred["PE_binds"] == 1]
        p = pred.iloc[0]
        row = rows[p["orbit_id"]]
        orb, tw, K, m = row["orb"], row["twist"], int(p["K"]), (int(p["m_1"]), int(p["m_2"]))
        nb.normal_basis = ORIGINAL_BASIS
        base = radii(orb, tw, K, m)
        out = {"base": base, "base_equals_predictions_csv": {k: float(base[k] / float(p[k]) - 1.0) for k in ("rho_geo", "E_perp", "P", "rho_S2")},
               "ladder_step_note": "relative changes below are (value / base - 1)"}
        # (c) the starting state changed by a relative 1e-13 (the record holds 16 or 17 digits; closure errors are near 1e-12)
        ch = []
        for rep in range(n_rep):
            rng = np.random.default_rng([20261226, 77, rep])
            orb2 = dict(orb, state0=(np.asarray(orb["state0"], float) * (1.0 + 1e-13 * rng.standard_normal(12))).tolist())
            r = radii(orb2, tw, K, m)
            ch.append({k: r[k] / base[k] - 1.0 for k in ("rho_geo", "E_perp", "P", "kappa_exact", "rho_S2")})
        out["state_changed_by_1e-13"] = ch
        # (b) another basis of the same space at every phase
        ch = []
        for rep in range(n_rep):
            rng = np.random.default_rng([20261226, 78, rep])

            def turned(x, masses, dim, ell, u, _rng=rng):
                return ORIGINAL_BASIS(x, masses, dim, ell, u) @ random_rotation(_rng)
            nb.normal_basis = turned
            r = radii(orb, tw, K, m)
            ch.append({k: r[k] / base[k] - 1.0 for k in ("rho_geo", "E_perp", "P", "kappa_exact", "rho_S2")})
        out["basis_turned_at_every_phase"] = ch
        # (a) one rotation for all phases (the same as another cloud of 128 directions)
        ch = []
        for rep in range(n_rep):
            Q = random_rotation(np.random.default_rng([20261226, 79, rep]))

            def turned1(x, masses, dim, ell, u, _Q=Q):
                return ORIGINAL_BASIS(x, masses, dim, ell, u) @ _Q
            nb.normal_basis = turned1
            r = radii(orb, tw, K, m)
            ch.append({k: r[k] / base[k] - 1.0 for k in ("rho_geo", "E_perp", "P", "kappa_exact", "rho_S2")})
        out["basis_turned_by_one_rotation"] = ch
        nb.normal_basis = ORIGINAL_BASIS
        res["orbits"][s] = out
        print("DEVELOPMENT PHASE:", s, "base equals predictions.csv:", {k: f"{v:+.1e}" for k, v in out["base_equals_predictions_csv"].items()}, flush=True)
        for key in ("state_changed_by_1e-13", "basis_turned_at_every_phase", "basis_turned_by_one_rotation"):
            for q in ("rho_geo", "E_perp", "P", "rho_S2"):
                v = np.array([c[q] for c in out[key]])
                print(f"   {key:32s} {q:8s} largest |change| {np.abs(v).max():.2e}   changes {[f'{x:+.1e}' for x in v]}", flush=True)
    pathlib.Path(sys.argv[1]).write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
