import sys, time, math, numpy as np
import f_lib as F, g_kepler as G
masses = (float(sys.argv[2]), float(sys.argv[1]), 1.0)   # m1 outer planet, m2 inner planet, m3 star
p, q = int(sys.argv[3]), int(sys.argv[4])
for eps_in in [float(a) for a in sys.argv[5].split(",")]:
  for side in (1, -1):
    for eo in (-0.5,-0.3,-0.15,-0.05, 0.05, 0.15, 0.3, 0.5):
        t0=time.time()
        r = G.solve_at(masses, p, q, eps_in, eo, side, +1)
        y=r["y"]
        ok=r["converged"]
        s=""
        if ok:
            d=F.describe(F.start_state(y,masses),masses,y[3],y[4])
            s="wind %s in %.4f out %.4f eo %.4f th %.5f T %.4f x1 %.4f" % (G.winding_ok(d,p,q,1), d["winding"]["pair23"]["inner_turns"], d["winding"]["pair23"]["outer_turns"], G.eps_out_of(y,masses), y[4], y[3], y[0])
        print("ein %.2f side %2d eo0 %.2f conv %s res %.1e it %d %.2fs %s %s" % (eps_in, side, eo, ok, r["residual"], r["iters"], time.time()-t0, s, r["error"] or ""))
