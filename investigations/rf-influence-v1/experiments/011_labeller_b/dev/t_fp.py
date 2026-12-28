"""Development check: fixed-point Taylor integrator against DOP853 and against itself (figure-eight)."""
import sys, time, math, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
from fractions import Fraction
import mpmath; mpmath.mp.prec = 400
from rfi import catalog
from rfi_b import jacobi, dp853, reduce, taylor_fp
recs = {r["id"]: r for r in catalog.load("benchmarks")}
r = recs["bench-figure8-refined"]
ex = jacobi.exact_state(r)
zT_d, Phi_d, _ = dp853.propagate(r["masses"], [float(x) for x in ex["z"]], r["period"], rtol=3e-14, atol=1e-15)
out = {}
for p, tol in ((128, 1e-20), (192, 1e-30), (256, 1e-40)):
    zT, Phi, info = taylor_fp.propagate(ex["m"], ex["z"], ex["T"], p=p, tol=tol)
    sc = 2.0 ** -p
    dz = max(abs(zT[i] * sc - zT_d[i]) for i in range(8))
    dP = max(abs(Phi[i][j] * sc - Phi_d[i][j]) for i in range(8) for j in range(8))
    print(p, tol, info, "max|z-z_dp|", dz, "max|Phi-Phi_dp|", dP)
    out[p] = (zT, Phi)
for a, b in ((128, 192), (192, 256)):
    za = [mpmath.mpf(x) / 2**a for x in out[a][0]]; zb = [mpmath.mpf(x) / 2**b for x in out[b][0]]
    Pa = [mpmath.mpf(x) / 2**a for row in out[a][1] for x in row]; Pb = [mpmath.mpf(x) / 2**b for row in out[b][1] for x in row]
    print(a, "vs", b, "dz", mpmath.nstr(max(abs(x - y) for x, y in zip(za, zb)), 3), "dPhi", mpmath.nstr(max(abs(x - y) for x, y in zip(Pa, Pb)), 3))
