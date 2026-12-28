"""Campaign 2, phase 0, experiment 004: the columns of the development table that the conclusion of
the symbolic search rests on, compared with the files of campaign 1 they come from (read-only).

Compared for the 1,020 orbits of the search: h3_max, action_unit, the two stability angles (block
`twist` of the preparation file); rho_res, rho_geo, E_perp, kappa_exact, rho_S2, P_R, P_V
(dev_per_orbit.csv of experiment 132 for the 855, the orbit table of the round-4 test otherwise);
rho50 and its code (same two kinds of file). Writes results/004_symbolic_search/checks_sources.json.

  env -u RFI_UNSEAL_LOCKBOX PYTHONDONTWRITEBYTECODE=1 <V1>/.env/bin/python -B check_sources.py
"""
import json
import os

import numpy as np
import pandas as pd

import sslib as S

V1 = os.path.abspath(os.path.join(S.V2, "..", "rf-influence-v1"))


def main():
    d, X, y, unit, units = S.load("family_group")
    out = {"orbits": int(len(d))}
    # 1. preparation files
    cache, worst, nfound = {}, {"h3_max": 0.0, "action_unit": 0.0, "omega": 0.0}, 0
    for _, r in d.iterrows():
        f = r.src_orbit.split(";")[0]
        if f not in cache:
            recs = {}
            with open(os.path.join(V1, f)) as fh:
                for line in fh:
                    q = json.loads(line)
                    recs[q["id"]] = q.get("twist") or {}
            cache[f] = recs
        tw = cache[f].get(r.orbit_id, {})
        if "h3_max" not in tw:
            continue
        nfound += 1
        worst["h3_max"] = max(worst["h3_max"], abs(tw["h3_max"] / r.h3_max - 1))
        worst["action_unit"] = max(worst["action_unit"], abs(tw["action_unit"] / r.action_unit - 1))
        worst["omega"] = max(worst["omega"], abs(sorted(tw["omega"])[0] - min(r.omega_1, r.omega_2)),
                             abs(sorted(tw["omega"])[1] - max(r.omega_1, r.omega_2)))
    out["preparation_files"] = {"orbits_with_a_twist_block_found": nfound,
                                "largest_relative_difference": {k: float(v) for k, v in worst.items()}}
    # 2. rule columns and measured radius
    cols = ["rho_res", "rho_geo", "E_perp", "kappa_exact", "rho_S2", "P_R", "P_V"]
    worst = {c: 0.0 for c in cols + ["rho50"]}
    ncmp, code_diff = 0, 0
    dev = pd.read_csv(os.path.join(V1, "results/132_round4_rule/dev_per_orbit.csv")).set_index("key")
    for s, g in d.groupby("set"):
        if g.key_855.notna().all():
            t = dev.loc[g.key_855]
            rho, code = t.rho50.to_numpy(), t.code.to_numpy()
        else:
            t = pd.read_csv(os.path.join(V1, "results/137_round4_test/test_run/%s/orbit_table.csv" % s)).set_index("orbit_id").loc[g.orbit_id]
            rho, code = t.rho50_v2_final.to_numpy(), t.rho50_code_v2_final.to_numpy()
        for c in cols:
            worst[c] = max(worst[c], float(np.abs(t[c].to_numpy() / g[c].to_numpy() - 1).max()))
        worst["rho50"] = max(worst["rho50"], float(np.abs(rho / g.rho50.to_numpy() - 1).max()))
        code_diff += int((code != g.rho50_code.to_numpy()).sum())
        ncmp += len(g)
    out["rule_and_measurement_files"] = {"orbits_compared": ncmp, "largest_relative_difference": worst,
                                         "codes_that_differ": code_diff}
    # 3. N3c against the stored N3 of round 3
    m = d.r3_N3.notna()
    out["N3c_against_r3_N3"] = {"orbits": int(m.sum()),
                                "largest_relative_difference": float(np.abs(d.N3c[m] / d.r3_N3[m] - 1).max())}
    # 4. the geometry computed here against the stored d_min and ell
    out["geometry_against_stored"] = {
        "d_min_largest_relative_difference": float(np.abs(d.d_min_c / d.d_min - 1).max()),
        "ell_largest_relative_difference": float(np.abs(d.ell_c / d.ell - 1).max()),
        "largest_closure_over_ell_after_one_period": float(d.closure_over_ell.max())}
    with open(os.path.join(S.OUT, "checks_sources.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
