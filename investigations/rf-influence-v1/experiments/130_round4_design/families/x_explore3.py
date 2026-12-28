# horseshoe feasibility: masses (mu, mu, 1), opposition start, x1 = -(1 + delta)
import sys, time, math, numpy as np
import f_lib as F, g_shoot as S
mu = float(sys.argv[1]); masses = (mu, mu, 1.0)
for delta in [float(a) for a in sys.argv[2].split(",")]:
    x1 = -(1.0 + delta)
    w2 = math.sqrt((1 + mu) / 1.0); w1 = -math.sqrt((1 + mu) / abs(x1))
    y3 = S.from_relative(masses, x1, w1, w2)
    t0 = time.time()
    state = F.start_state(np.array([y3[0], y3[1], y3[2], 1.0]), masses)
    grid, arr = S.path(state, masses, 2500.0, 0.05)
    sz = S.syzygies(grid, arr, masses, 3.0) if grid is not None else []
    print("delta %.3f: %d syzygies in t<2500; first five (t, defect, middle body): %s  [%.1fs]" % (delta, len(sz), [(round(z[0],1), round(z[1],4), z[3]) for z in sz[:5]], time.time()-t0))
    for z in sz[:2]:
        y0 = np.array([y3[0], y3[1], y3[2], 2*z[0], 2*z[2]])
        r = F.solve_sym(y0, masses, [F.pin(0, x1)], max_iter=300, max_rel_step=0.02)
        y = r["y"]
        print("   newton from t=%.1f: conv %s res %.1e it %d T %.3f (%.1f revolutions) theta %.4f" % (z[0], r["converged"], r["residual"], r["iters"], y[3], y[3]/(2*math.pi), y[4]))
        if r["converged"]:
            rec = F.make_record("x-hs-mu%g-d%.3f-T%.2f" % (mu, delta, y[3]), "explore_horseshoe", masses, y, {"mu": mu, "delta": delta})
            d = F.describe(F.start_state(y, masses), masses, y[3], y[4], n=6000)
            print("   clo %.1e pair12 turns %.3f (monotone %s) star turns %.3f" % (F.closure(rec), d["winding"]["pair12"]["inner_turns"], d["winding"]["pair12"]["inner_monotone"], d["winding"]["pair12"]["outer_turns"]))
            if "--blind" in sys.argv:
                print("   ", F.short(F.logged_blind(rec, "explore_horseshoe")))
