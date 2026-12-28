"""Development check: full ladder on the benchmarks and on the first Sofia records (prints only)."""
import sys, time, math, pathlib, json
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
from rfi import catalog
from rfi_b import labeller
which = sys.argv[1] if len(sys.argv) > 1 else "bench"
if which == "bench":
    recs = catalog.load("benchmarks")
else:
    recs = catalog.load("hristov", which)[: int(sys.argv[2])]
for r in recs:
    o = labeller.label_record(r, max_rung=int(sys.argv[3]) if len(sys.argv) > 3 else 1, mp_time_budget=300)
    exp = r["given"].get("stability_class_expected") or r["given"].get("linearly_stable")
    print(f"{o['id']:36s} exp={str(exp):11s} {o['verdict']:9s} rung={o['rung']} m={o['margin']:.6e} err={o['margin_err']:.1e} rho={o['rho'][0][0]:.12g},{o['rho'][1][0]:.12g} clo={o['closure_cart']:.1e} dpclo={o.get('dp_closure_cart', float('nan')):.1e} T={o['period']:.4g} {o['seconds']:.1f}s {o.get('stopped','')} {o.get('error','')} {o['reason']}")
    if which != "bench" and r["given"].get("stability_angles"):
        print("      published angles", r["given"]["stability_angles"], " B rho_str", o.get("rho_str"))
