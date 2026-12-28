"""Internal checks of labeller B (no catalogue stability data used except where stated).

    .env/bin/python experiments/011_labeller_b/checks.py        (about 2 minutes on a free core)

1. Variational equations against central finite differences of the flow (multiprecision).
2. Fixed-point Taylor integrator against DOP853 (state and variational matrix after one period).
3. Circular Lagrange benchmarks against the closed form  s^4 + s^2 + beta/4 = 0  (units of the
   angular velocity; rho = 2 cosh(2 pi s)).
4. Figure-eight against literature values as quoted in data/benchmarks/PROVENANCE.md.
5. Generic ("flag") reduction against the homographic reduction on elliptic Lagrange / Euler orbits.
6. Double precision against multiprecision margins on the benchmarks.
Writes results/011_labeller_b/checks.json.
"""
import cmath
import json
import math
from fractions import Fraction

from common import OUT, read_jsonl

if __name__ == "__main__":
    import mpmath
    from rfi import catalog
    from rfi_b import dp853, jacobi, labeller, taylor_fp

    out = {}
    bench = {r["id"]: r for r in catalog.load("benchmarks")}
    case2 = catalog.load("liliao_large", "roadmap_case2")
    probes = [bench["bench-figure8-refined"], bench["bench-hier-pro-ratio5-m1_1_0.01"], case2[0], case2[20000]]

    # 1. finite differences ------------------------------------------------------------------
    fd = []
    p, tol = 192, 1e-32
    delta = Fraction(1, 2 ** 50)
    for rec in probes:
        ex = jacobi.exact_state(rec)
        zT, Phi, info = taylor_fp.propagate(ex["m"], ex["z"], ex["T"], p=p, tol=tol)
        worst, scale = 0.0, max(abs(x) for row in Phi for x in row)
        for j in range(8):
            zp = list(ex["z"]); zp[j] += delta
            zm = list(ex["z"]); zm[j] -= delta
            a, _, _ = taylor_fp.propagate(ex["m"], zp, ex["T"], p=p, tol=tol)
            b, _, _ = taylor_fp.propagate(ex["m"], zm, ex["T"], p=p, tol=tol)
            for i in range(8):
                col = Fraction(a[i] - b[i]) / (2 * delta)
                worst = max(worst, abs(float(col - Phi[i][j]) / scale))
        fd.append({"id": rec["id"], "delta": float(delta), "max_rel_diff_Phi_vs_central_difference": worst,
                   "steps": info["steps"], "order": info["order"]})
        print("FD", fd[-1], flush=True)
    out["finite_difference"] = fd

    # 2. Taylor against DOP853 ---------------------------------------------------------------
    cmp_ = []
    for rec in probes:
        ex = jacobi.exact_state(rec)
        zT, Phi, info = taylor_fp.propagate(ex["m"], ex["z"], ex["T"], p=160, tol=1e-24)
        zd, Pd, _ = dp853.propagate(rec["masses"], [float(x) for x in ex["z"]], float(ex["T"]), rtol=3e-14, atol=1e-15)
        sc = 2.0 ** -160
        scale = max(abs(x) for row in Pd for x in row)
        cmp_.append({"id": rec["id"],
                     "max_abs_dz": max(abs(zT[i] * sc - zd[i]) for i in range(8)),
                     "max_rel_dPhi": max(abs(Phi[i][j] * sc - Pd[i][j]) for i in range(8) for j in range(8)) / scale})
        print("DP-MP", cmp_[-1], flush=True)
    out["taylor_vs_dop853"] = cmp_

    # 3. Routh closed form -------------------------------------------------------------------
    res = {r["id"]: r for r in read_jsonl(OUT / "bench.jsonl")}
    routh = []
    for i, rec in bench.items():
        if rec["given"].get("family") == "lagrange" and rec["given"].get("eccentricity") == 0.0:
            m1, m2, m3 = rec["masses"]
            beta = 27 * (m1 * m2 + m2 * m3 + m3 * m1) / (m1 + m2 + m3) ** 2
            rs = []
            for sgn in (1, -1):
                s2 = (-1 + sgn * cmath.sqrt(1 - beta)) / 2
                rs.append(2 * cmath.cosh(2 * math.pi * cmath.sqrt(s2)))
            mine = sorted((complex(a, b) for a, b in res[i]["rho"]), key=lambda c: (round(c.real, 6), c.imag))
            ref = sorted(rs, key=lambda c: (round(c.real, 6), c.imag))
            d = max(abs(x - y) / max(1, abs(y)) for x, y in zip(mine, ref))
            routh.append({"id": i, "beta": beta, "rho_closed_form": [[c.real, c.imag] for c in ref], "rho_B": res[i]["rho"], "max_rel_diff": d})
            print("ROUTH", i, beta, d, flush=True)
    out["routh_closed_form"] = routh

    # 4. figure-eight ------------------------------------------------------------------------
    lit = {"rho1": 2 * 0.99859998209203843, "rho2": 2 * -0.297596667518713, "source":
           "Kapela & Simo arXiv:1105.3235 sec. 5.2 as quoted in data/benchmarks/PROVENANCE.md (read there, not in the paper)"}
    b = res["bench-figure8-refined"]
    out["figure_eight"] = {"literature": lit, "rho_B": b["rho"],
                           "diff": [abs(b["rho"][0][0] - lit["rho1"]), abs(b["rho"][1][0] - lit["rho2"])]}
    print("FIG8", out["figure_eight"]["diff"], flush=True)

    # 5. two reductions ----------------------------------------------------------------------
    two = []
    for i, r in res.items():
        if r.get("xcheck_margin") is not None:
            last = r["runs"][-1]
            dr = max(abs(a[k] - b_[k]) / max(1.0, abs(a[0])) for a, b_ in zip(last["rho"], last["xcheck_rho"]) for k in (0, 1))
            two.append({"id": i, "margin_flag": r["margin"], "margin_homographic": r["xcheck_margin"], "rel_rho_diff": dr,
                        "sin_angle": r["sin_angle_time_rotation"]})
            print("TWO", two[-1], flush=True)
    out["flag_vs_homographic"] = two

    # 6. double precision against multiprecision ---------------------------------------------
    dpmp = []
    for i, rec in bench.items():
        o = labeller.run_mp(rec, 160, 1e-24)
        r = res[i]
        dpmp.append({"id": i, "margin_dp": r["dp_margin"], "margin_mp": o["margin"], "abs_diff": abs(r["dp_margin"] - o["margin"]),
                     "rel_diff": abs(r["dp_margin"] - o["margin"]) / max(1.0, abs(o["margin"])), "margin_err_dp": r["rungs"][0]["margin_err"],
                     "closure_mp": o["closure_cart"], "closure_dp": r["dp_closure_cart"], "sympl4_mp": o["sympl4"], "recip_c3_mp": o["recip_c3"]})
        print("DPMP", dpmp[-1], flush=True)
    out["dp_vs_mp_benchmarks"] = dpmp
    out["dp_vs_mp_all_within_dp_error_estimate"] = all(d["abs_diff"] <= 10 * d["margin_err_dp"] for d in dpmp)

    (OUT / "checks.json").write_text(json.dumps(out, indent=1))
    print("written", OUT / "checks.json")
