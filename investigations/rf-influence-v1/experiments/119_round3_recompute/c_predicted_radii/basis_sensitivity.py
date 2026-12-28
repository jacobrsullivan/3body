#!/usr/bin/env python
"""Round 3, protocol 8.4 step 5 (c): how the frozen basis of the reduced normal space reacts to a
change of the state in the last bits (the cause of the differences of the first pass).

For the earliest in-scope orbit of each set: the states at the 2,048 phases are computed twice,
at the phase times of the first pass (interpolation in units of time) and at those of the
pipeline (interpolation in fractions of the period, times T).  At every phase the frozen basis
`rfi.neighbourhood.normal_basis` and my own basis are evaluated on both states and compared.
Also: the singular values of the 8 x 12 matrix of conditions whose null space the frozen function
returns, and the effect of moving one coordinate of one state by one unit in the last place.

Reads only; writes basis_sensitivity.json.

Run:  PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B \
        experiments/119_round3_recompute/c_predicted_radii/basis_sensitivity.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recompute_c as rc  # noqa: E402
import recompute_c_pass2 as p2  # noqa: E402
from rfi.neighbourhood import conserved_gradients, metric_diagonal, symmetry_directions  # noqa: E402


def main():
    out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else rc.OUT / "basis_sensitivity.json"
    if out_path.exists():
        raise SystemExit(f"{out_path} exists: refused (nothing is overwritten)")
    G = rc.N_PHASES
    seed0 = np.random.default_rng(rc.OWN_SEED).standard_normal((12, 4))
    res = {}
    for s in rc.SETS:
        ids, _ = rc.earliest_in_scope(s, 1)
        orb = rc.prep_rows(s, ids)[ids[0]]["orb"]
        m = np.array(orb["masses"], dtype=float)
        x0 = np.array(orb["state0"], dtype=float)
        T, ell, u = float(orb["period"]), float(orb["ell"]), float(orb["u"])
        t1, _ = rc.phase_times(x0, m, T)
        tu, inv, _ = p2.phase_times_pipeline(x0, m, T)
        X1, _ = rc.states_and_jacobians(x0, m, np.concatenate([t1, [T]]))
        Xu, _ = rc.states_and_jacobians(x0, m, tu)
        X2 = Xu[inv]
        g = metric_diagonal(m, 2, ell, u)
        d_frozen, d_own, angle = [], [], []
        for i in range(G):
            B1 = rc.frozen_normal_basis(X1[i], m, 2, ell, u)
            B2 = rc.frozen_normal_basis(X2[i], m, 2, ell, u)
            d_frozen.append(float(np.max(np.abs(B1 - B2))))
            R = B1.T @ (g[:, None] * B2)                       # orthogonal 4 x 4: the turn between the two
            angle.append(float(np.degrees(np.arccos(np.clip((np.trace(R) - 0.0) / 4.0, -1.0, 1.0)))))
            O1 = rc.own_normal_basis(X1[i], m, ell, u, seed0)
            O2 = rc.own_normal_basis(X2[i], m, ell, u, seed0)
            d_own.append(float(np.max(np.abs(O1 - O2))))
        d_frozen, d_own = np.array(d_frozen), np.array(d_own)
        same = np.all(X1[:G] == X2[:G], axis=1)
        x = X2[G // 3]
        sg = np.sqrt(g)
        a = np.vstack([conserved_gradients(x, m, 2) / sg[None, :], symmetry_directions(x, m, 2) * sg[None, :]])
        a = a / np.linalg.norm(a, axis=1)[:, None]
        flips = 0
        for comp in range(12):
            xp = x.copy()
            xp[comp] = np.nextafter(xp[comp], np.inf)
            flips += int(np.max(np.abs(rc.frozen_normal_basis(x, m, 2, ell, u) - rc.frozen_normal_basis(xp, m, 2, ell, u))) > 1e-6)
        res[s] = {
            "orbit_id": ids[0],
            "largest_state_difference_between_the_two_sets_of_phase_times": float(np.max(np.abs(X1[:G] - X2[:G]))),
            "n_phases_with_bitwise_equal_states": int(same.sum()),
            "frozen_basis": {
                "n_phases_where_the_basis_differs_by_more_than_1e-6": int(np.sum(d_frozen > 1e-6)),
                "of_them_with_bitwise_equal_states": int(np.sum((d_frozen > 1e-6) & same)),
                "largest_entry_difference": float(d_frozen.max()),
                "median_mean_turn_angle_degrees_where_it_differs": float(np.median(np.array(angle)[d_frozen > 1e-6])) if np.any(d_frozen > 1e-6) else 0.0,
            },
            "own_basis": {"n_phases_where_the_basis_differs_by_more_than_1e-6": int(np.sum(d_own > 1e-6)),
                          "largest_entry_difference": float(d_own.max())},
            "singular_values_of_the_conditions_at_one_phase": [float(v) for v in np.linalg.svd(a, compute_uv=False)],
            "one_unit_in_the_last_place_in_one_coordinate_changes_the_frozen_basis_by_more_than_1e-6_for": f"{flips} of 12 coordinates",
        }
        print(s, json.dumps(res[s]))
    with open(out_path, "w") as f:
        json.dump(res, f, indent=1)
    print("written", out_path)


if __name__ == "__main__":
    main()
