"""Checks of rule4.py. Run as a program from this folder (not with pytest in the campaign folder):

    ../../../.env/bin/python -B test_rule4.py

DESIGN PHASE of round 4; development orbits only; reads the cache that r4_frames.py wrote.
Each check prints one line and the program ends with "ALL CHECKS PASSED" or stops at the first failure.
"""
import math
import sys

import numpy as np

import r4_data as D
import rule4 as R

sys.path.insert(0, str(D.ROOT / "experiments" / "110_round3_test"))



def check(name, ok, detail=""):
    print(("ok    " if ok else "FAIL  ") + name + (("  [" + detail + "]") if detail else ""))
    if not ok:
        raise SystemExit(1)


def python_uniform(seed, g, k, a):
    mask = (1 << 64) - 1
    c = ((seed << 40) + (g << 24) + (k << 4) + a + 1) & mask
    z = (c * 0x9E3779B97F4A7C15) & mask
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & mask
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & mask
    z ^= z >> 31
    return ((z >> 11) + 0.5) / 9007199254740992.0


def main():
    # 1. the generator: numpy's 64-bit arithmetic against Python whole numbers
    u = R.uniforms(np.array([0, 1, 777, 2047]), 256, 1)
    worst = 0.0
    for gi, g in enumerate((0, 1, 777, 2047)):
        for k in (0, 1, 100, 255):
            for a in range(12):
                worst = max(worst, abs(u[gi, k, a] - python_uniform(1, g, k, a)))
    check("generator equals the whole-number arithmetic of the text", worst == 0.0, "largest difference %g" % worst)
    u5 = R.uniforms(np.array([3]), 8, 5)
    check("generator, another seed", all(u5[0, k, a] == python_uniform(5, 3, k, a) for k in range(8) for a in range(12)))
    n = R.normals(np.arange(64), 256, 1)
    check("normals: mean and variance", abs(n.mean()) < 0.01 and abs(n.var() - 1.0) < 0.01, "mean %.4f variance %.4f" % (n.mean(), n.var()))
    check("nested clouds: the first 64 directions of a phase do not depend on the cloud size",
          np.array_equal(R.normals(np.arange(4), 64, 1), R.normals(np.arange(4), 256, 1)[:, :64]))

    # 2. line classes
    check("line class: unchanged under k -> -k", all(R.line_class(k1, k2, s) == R.line_class(-k1, -k2, s)
                                                      for k1 in range(-3, 4) for k2 in range(-3, 4) for s in ((1, 1), (1, -1), (-1, 1), (-1, -1))))
    check("line class: unchanged when omega_1 is read as 1 - omega_1", all(R.line_class(k1, k2, (s1, s2)) == R.line_class(-k1, k2, (-s1, s2))
                                                                             for k1 in range(-3, 4) for k2 in range(-3, 4) for s1 in (1, -1) for s2 in (1, -1)))
    check("line class: examples", R.line_class(1, -1, (1, 1)) == "definite" and R.line_class(1, -1, (1, -1)) == "indefinite"
          and R.line_class(0, 3, (1, -1)) == "single" and R.line_class(1, 2, (-1, -1)) == "indefinite")

    import r3_candidates as C
    import r3_caps as CAP
    from rfi import neighbourhood as nb
    recs = [D.round3("U")[5], D.round3("D")[3], D.round3("L")[10], D.development("devA")[7], D.development("devH")[20]]
    for rec in recs:
        tag = rec["key"]
        tw = rec["twist"]
        pd = R.phase_data(rec["orb"], tw["omega"])
        cached = D.load_phase_data(rec)
        check(tag + ": phase data equal the cache", np.array_equal(pd["X"], cached["X"]) and np.array_equal(pd["PV"], cached["PV"]))
        # 3. conditions against the frozen functions
        sg = R.metric_sqrt(pd["masses"], pd["ell"], pd["u"])
        worst = 0.0
        for g in (0, 511, 1300):
            x = pd["X"][g]
            a = np.vstack([nb.conserved_gradients(x, pd["masses"], 2) / sg[None, :], nb.symmetry_directions(x, pd["masses"], 2) * sg[None, :]])
            a = a / np.linalg.norm(a, axis=1)[:, None]
            worst = max(worst, float(np.abs(a - R.condition_rows(pd["X"][g:g + 1], pd["masses"], pd["ell"], pd["u"])[0]).max()))
        check(tag + ": conditions equal the frozen gradients and symmetry directions", worst < 1e-13, "%.1e" % worst)
        # 4. lines against the frozen function
        mine = sorted(R.primitive_lines(tw["omega"], rec["K"], rec["m"]))
        theirs = sorted(C.primitive_lines(tw["omega"], rec["K"], rec["m"]))
        check(tag + ": lines equal the frozen function", mine == theirs, "%d lines" % len(mine))
        # 5. the registered numbers of round 3 with the frozen basis and the registered cloud
        hull, _ = R.shape_hull(pd)
        s, wt = R.mode_squares_in_basis(pd, C.fixed_directions(C.GEO_SEED, C.GEO_NDIR), "frozen_svd", 2)
        o = R.radii(s, wt, tw["omega"], tw["sigma"], tw["tau"], tw["action_unit"], rec["K"], rec["m"], hull)
        d = max(abs(o["rho_geo"] / rec["rho_geo"] - 1), abs(o["E_perp"] / rec["E_perp"] - 1), abs(o["P"] / rec["P"] - 1))
        check(tag + ": registered rho_geo, E_perp, P of round 3 reproduced", d < 1e-9, "%.1e" % d)
        # 6. four routes, one number
        ref = None
        worst = 0.0
        for route in ("projector", "frozen_svd", "qr_complete", "fixed_projected"):
            s, wt = R.mode_squares(pd, 64, 1, route)
            o = R.radii(s, wt, tw["omega"], tw["sigma"], tw["tau"], tw["action_unit"], rec["K"], rec["m"], hull)
            if ref is None:
                ref, s_ref = o, s
            worst = max(worst, abs(o["P"] / ref["P"] - 1), abs(o["rho_geo"] / ref["rho_geo"] - 1), abs(o["E_perp"] / ref["E_perp"] - 1))
        check(tag + ": projector and three bases give one number", worst < 1e-9, "%.1e" % worst)
        # 7. excursions: search against the full maximum
        e1, e2 = R.excursions(s_ref, hull), R.excursions(s_ref, hull, brute=True)
        check(tag + ": excursion by search equals the full maximum", float(np.abs(e1 / e2 - 1).max()) < 1e-12, "%.1e" % float(np.abs(e1 / e2 - 1).max()))
        # 8. the level rule against the frozen function
        v = np.random.default_rng(3).standard_normal(5000)
        w = np.random.default_rng(4).random(5000)
        check(tag + ": level rule equals the frozen one", R.weighted_level(v, w) == CAP.half_weight_level(v, w))
        # 9. kappa: closed form against the stored value
        k1, k2 = R.kappas(pd)
        if rec.get("kappa_exact") is not None and math.isfinite(float(rec["kappa_exact"])):
            check(tag + ": kappa_exact by the projector equals the stored value", abs((k1 + k2) / float(rec["kappa_exact"]) - 1) < 1e-9)
        # 10. the mean of s_j over the cloud is kappa_j (uniform directions)
        s, wt = R.mode_squares(pd, 256, 1)
        mean = (s * wt[:, None]).sum(axis=0)
        check(tag + ": cloud mean of the mode squares is kappa_j within 2 %", abs(mean[0] / k1 - 1) < 0.02 and abs(mean[1] / k2 - 1) < 0.02,
              "%.4f %.4f" % (mean[0] / k1, mean[1] / k2))
        # 11. predict() end to end equals the pieces
        full = R.predict(rec["orb"], tw, rec["K"], rec["m"])
        o = R.radii(s, wt, tw["omega"], tw["sigma"], tw["tau"], tw["action_unit"], rec["K"], rec["m"], hull)
        check(tag + ": predict() equals its pieces", full["P"] == o["P"] and full["rho_geo"] == o["rho_geo"] and full["E_perp"] == o["E_perp"])
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
