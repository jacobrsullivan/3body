"""Development check: multiprecision path against published stability angles (Sofia tables)."""
import sys, time, math, pathlib, json
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
import mpmath
from rfi import catalog
from rfi_b import labeller
recs = [r for r in catalog.load("hristov", sys.argv[1]) if r["given"].get("stability_angles")]
idx = [int(x) for x in sys.argv[2].split(",")]
for i in idx:
    r = recs[i]
    t = time.time()
    o = labeller.run_mp(r, int(sys.argv[3]), float(sys.argv[4]))
    mpmath.mp.prec = 300
    nus = sorted(mpmath.acos(mpmath.mpf(s[0]) / 2) / (2 * mpmath.pi) for s in o["rho_str"])
    pub = sorted(mpmath.mpf(s) for s in r["given"]["stability_angles"])
    print(r["id"], "T=%.4g" % r["period"], "steps", o["steps"], "order", o["order"], "p", o["p_bits"], "%.1fs" % (time.time() - t), "closure %.1e" % o["closure_cart"], "margin", o["margin_str"][:25],
          "sympl4 %.1e recip %.1e leak %.1e" % (o["sympl4"], o["recip_c3"], o["leak"]))
    for a, b in zip(nus, pub):
        print("    nu_B", mpmath.nstr(a, 32), " published", mpmath.nstr(b, 32), " diff", mpmath.nstr(a - b, 3))
