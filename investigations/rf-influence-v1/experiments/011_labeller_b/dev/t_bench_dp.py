"""Development check: double-precision path of labeller B on the 21 benchmarks (prints only)."""
import sys, time, math, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
from rfi import catalog
from rfi_b import jacobi, dp853, reduce
recs = catalog.load("benchmarks")
for r in recs:
    m = r["masses"]; z0 = jacobi.to_jacobi(m, r["q0"], r["v0"]); c = jacobi.constants(m)
    th = r["relative_rotation"]
    row=[]
    for rtol in (1e-11, 1e-13):
        t=time.time()
        zT, Phi, info = dp853.propagate(m, z0, r["period"], rtol=rtol, atol=rtol*1e-2)
        dt=time.time()-t
        a = reduce.analyse(c, z0, zT, Phi, math.cos(th), math.sin(th))
        row.append(a)
    a=row[-1]
    xc = a.get('xcheck_margin'); xc = "-" if xc is None else f"{abs(xc-a['margin']):.1e}"
    print(f"{r['id']:38s} {r['given'].get('stability_class_expected'):12s} br={a['branch'][:4]} sin={a['sin_angle_time_rotation']:.1e} hom={a['homographic_residual']:.1e} clo={a['closure_cart']:.1e} rho=({a['rho'][0][0]:.10g},{a['rho'][0][1]:.3g}),({a['rho'][1][0]:.10g},{a['rho'][1][1]:.3g}) m={a['margin']:.6g} dm={abs(row[0]['margin']-a['margin']):.1e} s4={a['sympl4']:.1e} rec={a['recip_c3']:.1e},{a['recip_det']:.1e} rsp={a['recip_margin_spread']:.1e} fl={a['roundoff_floor']:.1e} fix={a['fix_time']:.1e},{a['fix_rot']:.1e} leak={a.get('leak',-1):.1e} xc={xc} nfev={info['nfev']} {dt:.2f}s")
