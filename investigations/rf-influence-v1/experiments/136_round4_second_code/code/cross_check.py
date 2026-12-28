#!/usr/bin/env python
"""Own cross-check of the integration: the registered cloud with the Taylor
integrator (heyoka, tolerance 1e-18) against the same code with an explicit
Runge-Kutta method of order 8 (scipy DOP853, rtol 1e-13, atol 1e-15, own
right-hand side in numpy).  Development orbits and stand-ins only.

    python -B cross_check.py prep.jsonl out.json id [id ...]

Written 27 December 2026 by an AI research agent (label "second-code").
"""
import json
import sys

import r4second as r

KEYS = ("rho_geo_s1", "rho_res_s1", "E_perp_s1", "P_R_s1", "P_V_s1", "rho_S2", "kappa_exact")
FLAGS = ("flag_cap_R_s1", "flag_cap_V_s1", "flag_ill_R_s1", "flag_ill_V_s1", "flag_signdef_carrier_s1",
         "carrier_R_s1", "carrier_V_s1", "turning_points", "n_lines")


def main():
    prep, out = sys.argv[1], sys.argv[2]
    ids = set(sys.argv[3:])
    rows = [json.loads(ln) for ln in open(prep)]
    rows = [o for o in rows if o["id"] in ids]
    rec = []
    one = (("s1", "text", 1),)
    for o in rows:
        r.INTEGRATOR = "heyoka"
        a = r.predict(o, clouds=one, with_k_check=False)
        r.INTEGRATOR = "dop853"
        b = r.predict(o, clouds=one, with_k_check=False)
        r.INTEGRATOR = "heyoka"
        d = {k: (abs(b[k] / a[k] - 1.0) if a[k] not in (None, 0) and b[k] is not None else None) for k in KEYS}
        same = all(a[k] == b[k] for k in FLAGS)
        rec.append(dict(id=o["id"], period=o["orb"]["period"], status_taylor=a["status"], status_dop853=b["status"],
                        reldiff=d, flags_and_carriers_equal=bool(same),
                        cpu_taylor=a["cpu_integration"], cpu_dop853=b["cpu_integration"]))
        print(o["id"], a["status"], b["status"], " ".join("%s %.2g" % (k, v) for k, v in d.items() if v is not None),
              "flags equal" if same else "FLAGS DIFFER", flush=True)
    worst = {k: max((x["reldiff"][k] for x in rec if x["reldiff"][k] is not None), default=None) for k in KEYS}
    json.dump(dict(code=r.VERSION, rtol=r.DOP_RTOL, atol=r.DOP_ATOL, largest=worst, orbits=rec), open(out, "w"), indent=1)
    print("largest", worst)


if __name__ == "__main__":
    main()
