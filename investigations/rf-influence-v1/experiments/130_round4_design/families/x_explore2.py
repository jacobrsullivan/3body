import sys, time, math, numpy as np
import f_lib as F, g_kepler as G
mi, mo, p, q, sense = float(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
masses = (mo, mi, 1.0)
if len(sys.argv) > 8:
    masses = (mo, mi, float(sys.argv[8]))
for eps_in in [float(a) for a in sys.argv[6].split(",")]:
  for side in (1, -1):
    seen=[]
    for eo in [float(a) for a in sys.argv[7].split(",")]:
        r = G.solve_at(masses, p, q, eps_in, eo, side, sense)
        y=r["y"]
        if not r["converged"]:
            print("ein %.3f side %2d eo0 %.2f not converged res %.1e" % (eps_in, side, eo, r["residual"])); continue
        if any(np.max(np.abs(y-s))<1e-8 for s in seen):
            continue
        seen.append(y)
        d=F.describe(F.start_state(y,masses),masses,y[3],y[4])
        rid="x-%g-%g-%d:%d-s%d-ein%.3f-side%d-eo%.4f" % (mi,mo,p,q,sense,eps_in,side,G.eps_out_of(y,masses))
        rec=F.make_record(rid,"explore",masses,y,{"p":p,"q":q,"eps_in":eps_in,"side":side,"sense":sense})
        row=F.logged_blind(rec,"explore")
        print("wind %s in %.4f out %.4f eo %.4f th %.5f T %.3f x1 %.3f dmin/dmax %.3f || %s" % (G.winding_ok(d,p,q,sense), d["winding"]["pair23"]["inner_turns"], d["winding"]["pair23"]["outer_turns"], G.eps_out_of(y,masses), y[4], y[3], y[0], d["d_min_over_d_max"], F.short(row)))
