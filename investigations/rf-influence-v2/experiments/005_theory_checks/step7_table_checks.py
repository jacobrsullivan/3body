"""Step 7. The columns of the development table that the conclusions of this experiment rest on,
compared with the files of campaign 1 they come from (read only), by a script that shares no
code with the builder of the table.

  a. round-4 test sets K, U4, N2, N3: rho50 and its code from orbit_table.csv; P_V, rho_res,
     rho_geo, E_perp, cap, rho_S2, kappa_exact, omega, tau, action unit, K, m, masses from the
     sealed predictions.csv; h2_max, h3_max, kappa-free quantities from prep.jsonl (twist).
  b. the 855 development orbits of rounds 1 to 3: rho50, P_V, rho_res, E_perp, cap, rho_S2 from
     results/132_round4_rule/dev_per_orbit.csv, joined on key_855.
  c. cap = 1.41 / E_perp and P_V = min(rho_res, cap) re-formed from the stored columns.
Prints the largest relative difference per column and the number of rows compared.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import theory_lib as T

V1 = T.V2.parent / "rf-influence-v1"


def rel(a, b):
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    ok = np.isfinite(a) & np.isfinite(b)
    den = np.maximum(np.abs(b[ok]), 1e-300)
    return int(ok.sum()), float(np.max(np.abs(a[ok] - b[ok]) / den)) if ok.any() else float("nan")


def main():
    d = pd.read_csv(T.TABLE, low_memory=False)
    out = {}
    for S in ("K", "U4", "N2", "N3"):
        base = V1 / "results" / "137_round4_test" / "test_run" / S
        t = d[d.set == S].set_index("orbit_id")
        ot = pd.read_csv(base / "orbit_table.csv").set_index("orbit_id")
        pr = pd.read_csv(base / "predictions.csv").set_index("orbit_id")
        rcol = [c for c in ot.columns if c in ("rho50", "rho_50", "rho50_v2_final", "rho50_final")]
        res = {"rows": len(t)}
        if not rcol:
            raise SystemExit("no measured-radius column in orbit_table.csv of " + S)
        res["rho50"] = rel(t.rho50, ot.loc[t.index, rcol[0]])
        res["rho50_code"] = rel(t.rho50_code, ot.loc[t.index, "rho50_code_v2_final"])
        for c in ("P_R", "P_V", "rho_geo", "rho_res", "E_perp", "cap", "rho_S2", "kappa_exact", "omega_1", "omega_2",
                  "tau_11", "tau_12", "tau_22", "action_unit", "K", "m_1", "m_2", "m1", "m2", "m3"):
            s = t[t.P_R.notna()]
            res[c] = rel(s[c], pr.loc[s.index, c])
        tw = {}
        for line in open(base / "prep.jsonl"):
            r = json.loads(line)
            if (r.get("twist") or {}).get("status") == "ok":
                tw[r["id"]] = r["twist"]
        s = t[t.h2_max.notna()]
        res["h2_max"] = rel(s.h2_max, [tw[i]["h2_max"] for i in s.index])
        res["h3_max"] = rel(s.h3_max, [tw[i]["h3_max"] for i in s.index])
        out[S] = res
    dp = pd.read_csv(V1 / "results" / "132_round4_rule" / "dev_per_orbit.csv").set_index("key")
    s = d[d.in_855 == 1].set_index("key_855")
    res = {"rows": len(s)}
    for a, b in (("rho50", "rho50"), ("P_V", "P_V"), ("P_R", "P_R"), ("rho_res", "rho_res"), ("rho_geo", "rho_geo"),
                 ("E_perp", "E_perp"), ("cap", "cap"), ("rho_S2", "rho_S2")):
        res[a] = rel(s[a], dp.loc[s.index, b])
    out["the_855"] = res
    p = d[d.P_R.notna()]
    out["cap_equals_1.41_over_E_perp"] = rel(p.cap, 1.41 / p.E_perp)
    out["P_V_equals_min_rho_res_cap"] = rel(p.P_V, np.minimum(p.rho_res, p.cap))
    out["P_R_equals_min_rho_geo_cap"] = rel(p.P_R, np.minimum(p.rho_geo, p.cap))
    json.dump(out, open(T.OUT / "table_checks.json", "w"), indent=1)
    worst = 0.0
    for k, v in out.items():
        if isinstance(v, dict):
            w = max(x[1] for x in v.values() if isinstance(x, tuple))
            print(k, "rows", v["rows"], "columns compared", sum(isinstance(x, tuple) for x in v.values()),
                  "largest relative difference", w)
        else:
            w = v[1]
            print(k, "rows", v[0], "largest relative difference", w)
        worst = max(worst, w)
    print("largest relative difference over all comparisons", worst)


if __name__ == "__main__":
    main()
