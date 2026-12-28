"""Numerical confirmation of the starting-state parametrisation of source "liliao_planar".

What is done for each tested record (planar three-body problem, G = 1, one stated period T)
------------------------------------------------------------------------------------------
A. DOUBLE PRECISION  heyoka.taylor_adaptive, tol 1e-18, state built from the loader's floats,
   with first-order variational equations.
     closure_double        max |q(T)-q(0)|, |v(T)-v(0)| over all components (inertial frame, nothing
                           undone: relative_rotation is 0.0 for this source)
     energy, angular momentum, centre of mass, total momentum at t = 0; energy drift over T
     min_pair_distance_double   smallest pair distance seen in this run
   Double precision turned out NOT to be good enough for many of these orbits: they have very
   close approaches (down to 1e-6 and below), where the subtraction x_j - x_i loses digits.
   The relative energy drift (up to 1e-6 and more) shows it. Hence part B.

B. MULTIPRECISION (heyoka.real, 128 bit = 38 digits, tol 1e-30), state rebuilt from the ORIGINAL
   decimal strings (record["ic_strings"]) in the source's own frame.
     closure_mp            same closure measure, now free of round-off
     rounding_bound        first-order size the closure error may have if the true orbit is exactly
                           periodic and the only error is rounding of the two published starting
                           numbers and of T to 10 decimals (half a unit = 5e-11 each):
                              5e-11 * ( |dc/da|_max + |dc/db|_max + |f(y(T))|_max )
                           c = y(T) - y(0), (a, b) = (v1, v2) or (x, y); derivatives by one-sided
                           finite differences (step 1e-16) in multiprecision.
     ratio                 closure_mp / rounding_bound
     Newton test           one Gauss-Newton step on (a, b, T) to remove the closure error (least
                           squares, 12 equations, 3 unknowns), then a fresh integration:
                             newton_correction_units = (da, db, dT) in units of the last published
                                                       decimal (1e-10)
                             closure_after_newton    closure of the corrected state
                           If the closure collapses after a correction of about one unit of the
                           last decimal, a genuinely periodic orbit sits right at the published
                           numbers: the parametrisation is confirmed and the published digits are
                           good. If it collapses after a larger correction, the parametrisation is
                           still confirmed but the last published digits are not all correct.
     min_pair_distance     smallest distance between two bodies (sampled at step ends)
     free-fall only: max speed at T/2 (a free-fall orbit stops again at half period) and the
     position difference at T/2 (must NOT vanish, otherwise T would be two periods).

Verdict per record ("verdict")
    "periodic_within_rounding"   closure collapses (see NEWTON_OK) and |da|,|db|,|dT| <= 1 unit
    "periodic_digits_off"        closure collapses, but a correction of more than 1 unit was needed
    "not_confirmed"              closure does not collapse after one Newton step

Sample: first 5, last 5 and 30 random records (fixed seed) of each subset; --all tests everything.

Run from anywhere (the 120-record sample took 105 CPU-minutes, 16 minutes of wall time with 8
processes on a busy 14-core machine; one long orbit can take several minutes):
    python data/liliao_planar/validate.py                -> validation.json      (120 records)
    python data/liliao_planar/validate.py --all          -> validation_all.json  (2360 records)
    options: --procs N (default 6), --subset NAME
"""
from __future__ import annotations

import argparse
import datetime
import json
import math
import multiprocessing as mp
import os
import random
import sys
import time

import numpy as np
import heyoka as hy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import loader  # noqa: E402

# Only development-tier subsets are validated here (same defect as finding 2b of
# notes/11_completeness_review.md, found on 25 December 2026 while that finding was repaired).
# run_record() stores, per record, the spectral radius of a monodromy matrix
# ("monodromy_spectral_radius_double_unvetted"), which is stability data; so this script must
# not run over a lock-box subset (tier "lockbox" in rfi.catalog.TIERS) before its opening.
# Until 25 December this script sampled every subset of loader.SUBSETS; the output of that run
# lies in sealed/validation.json (data/SEALED_FILES.md).
sys.path.insert(0, os.path.join(HERE, "..", "..", "src"))
from rfi import catalog as _catalog  # noqa: E402   (only the tier table is used)

OPEN_SUBSETS = tuple(s for s in loader.SUBSETS if _catalog.tier(loader.SOURCE, s) == "dev")

SEED = 20261224
N_RANDOM = 30
TOL_DOUBLE = 1e-18
PREC = 128                # bits of the multiprecision runs (about 38 decimal digits)
TOL_MP = 1e-30
FD_STEP = "1e-16"         # finite-difference step for dc/da, dc/db in the multiprecision runs
UNIT = 1e-10              # one unit of the last published decimal
HALF_UNIT = 5e-11
N = 12                    # x1,y1,x2,y2,x3,y3,vx1,vy1,vx2,vy2,vx3,vy3
MAX_STEPS_MP = 3_000_000  # safety stop for one multiprecision integration


def newton_ok(before: float, after: float) -> bool:
    """Closure 'collapses' if one Newton step reduces it at least 100-fold or below 1e-12."""
    return after <= max(1e-12, 1e-2 * before)


# ----------------------------------------------------------------------------- equations
def _equations():
    q = hy.make_vars("x1", "y1", "x2", "y2", "x3", "y3")
    v = hy.make_vars("vx1", "vy1", "vx2", "vy2", "vx3", "vy3")
    m = [hy.par[0], hy.par[1], hy.par[2]]
    acc = [[hy.expression(0.0), hy.expression(0.0)] for _ in range(3)]
    for i in range(3):
        for j in range(3):
            if i == j:
                continue
            dx = q[2 * j] - q[2 * i]
            dy = q[2 * j + 1] - q[2 * i + 1]
            r3 = (dx * dx + dy * dy) ** -1.5
            acc[i][0] = acc[i][0] + m[j] * dx * r3
            acc[i][1] = acc[i][1] + m[j] * dy * r3
    return [(q[k], v[k]) for k in range(6)] + [(v[2 * i + c], acc[i][c]) for i in range(3) for c in range(2)]


def build_double():
    """Double-precision integrator with variational equations; masses are parameters."""
    vsys = hy.var_ode_sys(_equations(), hy.var_args.vars, order=1)
    ta = hy.taylor_adaptive(vsys, [0.1 * (k + 1) for k in range(N)], pars=[1.0, 1.0, 1.0],
                            tol=TOL_DOUBLE, compact_mode=True)
    idx = np.zeros((N, N), dtype=int)
    for k in range(N, len(ta.state)):
        mi = ta.get_mindex(k)
        idx[mi[0], list(mi[1:]).index(1)] = k
    ident = np.array(ta.state[N:], dtype=float)
    return ta, idx, ident


def R(x):
    return hy.real(x, PREC)


def build_mp():
    return hy.taylor_adaptive(_equations(), [R(k + 1) for k in range(N)], pars=[R(1)] * 3,
                              fp_type=hy.real, prec=PREC, tol=R(TOL_MP), compact_mode=True)


def rhs(y, m):
    q = y[:6].reshape(3, 2)
    a = np.zeros((3, 2))
    for i in range(3):
        for j in range(3):
            if i != j:
                d = q[j] - q[i]
                a[i] += m[j] * d / (d @ d) ** 1.5
    return np.concatenate([y[6:], a.ravel()])


def invariants(y, m):
    q = y[:6].reshape(3, 2)
    v = y[6:].reshape(3, 2)
    m = np.asarray(m)
    kin = 0.5 * float(np.sum(m[:, None] * v * v))
    pot, dmin = 0.0, math.inf
    for i in range(3):
        for j in range(i + 1, 3):
            r = float(np.linalg.norm(q[i] - q[j]))
            dmin = min(dmin, r)
            pot -= m[i] * m[j] / r
    L = float(np.sum(m * (q[:, 0] * v[:, 1] - q[:, 1] * v[:, 0])))
    com = (m[:, None] * q).sum(0) / m.sum()
    mom = (m[:, None] * v).sum(0)
    return {"E": kin + pot, "L": L, "com": com.tolist(), "P": mom.tolist(), "dmin": dmin}


# ----------------------------------------------------------------------------- multiprecision state
def mp_problem(rec):
    """(masses, state(a, b) -> 12 reals, a, b, T) rebuilt from the original decimal strings."""
    s = rec["ic_strings"]
    if rec["given"]["subset"] == "freefall316":
        m = [R(s["m1"]), R(s["m2"]), R(s["m3"])]

        def state(a, b):
            z = R(0)
            return [R("-0.5"), z, R("0.5"), z, a, b, z, z, z, z, z, z]
        return m, state, R(s["x"]), R(s["y"]), R(s["T"])
    m3 = R(s["m3"])
    m = [R(1), R(1), m3]

    def state(a, b):
        z = R(0)
        return [R(-1), z, R(1), z, z, z, a, b, a, b, -2 * a / m3, -2 * b / m3]
    return m, state, R(s["v1"]), R(s["v2"]), R(s["T"])


def _pair_min(state, best):
    for i in range(3):
        for j in range(i + 1, 3):
            r = math.hypot(float(state[2 * i] - state[2 * j]), float(state[2 * i + 1] - state[2 * j + 1]))
            if r < best[0]:
                best[0] = r


def mp_flow(ta, m, y0, T, T_half=None, track=None):
    """Integrate to T in multiprecision.

    Returns (c = y(T)-y0 as float64, y(T) float64, y(T/2) float64 or None, number of steps).
    track: optional one-element list, updated with the smallest pair distance seen at step ends.
    """
    ta.time = R(0)
    ta.pars[:] = m
    ta.state[:] = y0
    kw = {"max_steps": MAX_STEPS_MP}
    if track is not None:
        _pair_min(y0, track)

        def cb(tint):
            _pair_min(tint.state, track)
            return True
        kw["callback"] = cb
    yh, nsteps = None, 0
    for target in ([T_half] if T_half is not None else []) + [T]:
        res = ta.propagate_until(target, **kw)
        nsteps += int(res[3])
        if res[0] != hy.taylor_outcome.time_limit:
            raise RuntimeError(f"multiprecision integration stopped: {res[0]} after {nsteps} steps")
        if target is not T:
            yh = np.array([float(x) for x in ta.state])
    st = ta.state
    c = np.array([float(st[k] - y0[k]) for k in range(N)])
    yT = np.array([float(x) for x in st])
    return c, yT, yh, nsteps


# ----------------------------------------------------------------------------- one record
_W = {}


def _init_worker():
    _W["double"] = build_double()
    _W["mp"] = build_mp()


def run_record(rec):
    if not _W:
        _init_worker()
    ta, idx, ident = _W["double"]
    tam = _W["mp"]
    m = rec["masses"]
    T = rec["period"]
    subset = rec["given"]["subset"]
    out = {"id": rec["id"], "subset": subset, "period": T, "masses": m}
    t_start = time.perf_counter()

    # ---------- A. double precision
    y0 = np.array([c for b in rec["q0"] for c in b] + [c for b in rec["v0"] for c in b], dtype=float)
    inv0 = invariants(y0, m)
    ta.time = 0.0
    ta.pars[:] = m
    ta.state[:N] = y0
    ta.state[N:] = ident
    dmin = [inv0["dmin"]]

    def cb(tint):
        s = tint.state
        for i in range(3):
            for j in range(i + 1, 3):
                r = math.hypot(s[2 * i] - s[2 * j], s[2 * i + 1] - s[2 * j + 1])
                if r < dmin[0]:
                    dmin[0] = r
        return True

    res = ta.propagate_until(T, callback=cb)
    E = inv0["E"]
    out.update({
        "energy": E, "angular_momentum": inv0["L"],
        "com_position_max": float(np.max(np.abs(inv0["com"]))),
        "total_momentum_max": float(np.max(np.abs(inv0["P"]))),
        "Tstar_recomputed": T * abs(E) ** 1.5,
        "Tstar_given": rec["given"]["scale_invariant_period_Tstar"],
    })
    if res[0] != hy.taylor_outcome.time_limit:
        out["double_status"] = f"integration stopped: {res[0]}"
    else:
        yT = np.array(ta.state[:N])
        Phi = np.array(ta.state)[idx]
        invT = invariants(yT, m)
        out.update({
            "double_status": "ok",
            "closure_double": float(np.max(np.abs(yT - y0))),
            "energy_drift_rel_double": float(abs(invT["E"] - E) / abs(E)),
            "angular_momentum_drift_double": float(abs(invT["L"] - inv0["L"])),
            "min_pair_distance_double": dmin[0],     # unreliable when the double run has drifted
            "n_steps_double": int(res[3]),
            # diagnostic only: Phi is taken along the double-precision trajectory of the rounded
            # state; unreliable whenever energy_drift_rel_double is not tiny
            "monodromy_spectral_radius_double_unvetted": float(np.max(np.abs(np.linalg.eigvals(Phi)))),
        })

    # ---------- B. multiprecision, from the original strings
    try:
        mm, state, a, b, Tm = mp_problem(rec)
        h = R(FD_STEP)
        y0m = state(a, b)
        dmin_mp = [math.inf]
        c0, yTm, yh, nsteps_mp = mp_flow(tam, mm, y0m, Tm, Tm / 2 if subset == "freefall316" else None,
                                         track=dmin_mp)
        ya = state(a + h, b)
        ca, _, _, _ = mp_flow(tam, mm, ya, Tm)
        yb = state(a, b + h)
        cb_, _, _, _ = mp_flow(tam, mm, yb, Tm)
        hf = float(h)
        Ja, Jb = (ca - c0) / hf, (cb_ - c0) / hf
        fT = rhs(yTm, m)
        clo = float(np.max(np.abs(c0)))
        bound = HALF_UNIT * (np.max(np.abs(Ja)) + np.max(np.abs(Jb)) + np.max(np.abs(fT)))
        J = np.stack([Ja, Jb, fT], axis=1)
        scale = np.linalg.norm(J, axis=0)
        delta = -np.linalg.lstsq(J / scale, c0, rcond=None)[0] / scale
        predicted = float(np.max(np.abs(c0 + J @ delta)))
        a1, b1, T1 = a + R(float(delta[0])), b + R(float(delta[1])), Tm + R(float(delta[2]))
        c1, _, _, _ = mp_flow(tam, mm, state(a1, b1), T1)
        after = float(np.max(np.abs(c1)))
        units = [float(d / UNIT) for d in delta]
        collapsed = newton_ok(clo, after)
        within = max(abs(u) for u in units) <= 1.0
        out.update({
            "mp_status": "ok",
            "closure_mp": clo,
            "closure_mp_pos": float(np.max(np.abs(c0[:6]))),
            "closure_mp_vel": float(np.max(np.abs(c0[6:]))),
            "rounding_bound": float(bound),
            "ratio": float(clo / bound),
            "sensitivity_dc_da_max": float(np.max(np.abs(Ja))),
            "sensitivity_dc_db_max": float(np.max(np.abs(Jb))),
            "newton_correction_units": units,          # (da, db, dT) / 1e-10
            "newton_predicted_closure": predicted,
            "closure_after_newton": after,
            # published value + correction (the correction is a float64, so about 16 digits of it are
            # meaningful); scientific notation as printed by heyoka.real
            "newton_corrected_strings": {"a": str(a1), "b": str(b1), "T": str(T1)},
            "min_pair_distance": dmin_mp[0],           # multiprecision run, sampled at step ends
            "n_steps_mp": nsteps_mp,
            "verdict": ("periodic_within_rounding" if collapsed and within else
                        "periodic_digits_off" if collapsed else "not_confirmed"),
        })
        if yh is not None:
            out["halfperiod_speed_max"] = float(np.max(np.abs(yh[6:])))
            out["halfperiod_position_diff_max"] = float(np.max(np.abs(yh[:6] - np.array([float(x) for x in y0m[:6]]))))
    except Exception as exc:                       # reported, never hidden
        out.update({"mp_status": f"failed: {exc!r}", "verdict": "not_confirmed"})
    out["wall_s"] = round(time.perf_counter() - t_start, 2)
    return out


# ----------------------------------------------------------------------------- sampling / summary
def sample(n, everything):
    if everything or n <= 10 + N_RANDOM:
        return list(range(n)), "all"
    rng = random.Random(SEED)
    mid = sorted(rng.sample(range(5, n - 5), N_RANDOM))
    return list(range(5)) + mid + list(range(n - 5, n)), \
        f"first 5 + last 5 + {N_RANDOM} random (random.Random({SEED}).sample(range(5, n-5), {N_RANDOM}))"


def quantiles(xs):
    xs = np.asarray(sorted(xs), dtype=float)
    if len(xs) == 0:
        return {}
    q = lambda p: float(np.quantile(xs, p))  # noqa: E731
    return {"n": int(len(xs)), "min": float(xs[0]), "q10": q(0.10), "q25": q(0.25), "median": q(0.5),
            "q75": q(0.75), "q90": q(0.90), "max": float(xs[-1])}


def decades(xs):
    return {f"<1e{e}": int(sum(1 for x in xs if x < 10.0 ** e)) for e in (-10, -9, -8, -7, -6, -5, -4, -3, -2)}


def summarise(rows):
    ok = [r for r in rows if r.get("mp_status") == "ok"]
    dbl = [r for r in rows if r.get("double_status") == "ok"]
    s = {"n_tested": len(rows), "n_mp_ok": len(ok), "n_mp_failed": len(rows) - len(ok),
         "verdicts": {v: sum(1 for r in rows if r["verdict"] == v) for v in
                      ("periodic_within_rounding", "periodic_digits_off", "not_confirmed")},
         "ids_not_confirmed": [r["id"] for r in rows if r["verdict"] == "not_confirmed"]}
    if ok:
        s.update({
            "closure_mp": quantiles([r["closure_mp"] for r in ok]),
            "closure_mp_decades": decades([r["closure_mp"] for r in ok]),
            "ratio_closure_over_rounding_bound": quantiles([r["ratio"] for r in ok]),
            "n_ratio_le_1": sum(1 for r in ok if r["ratio"] <= 1.0),
            "closure_after_newton": quantiles([r["closure_after_newton"] for r in ok]),
            "newton_correction_units_maxabs": quantiles([max(abs(u) for u in r["newton_correction_units"]) for r in ok]),
            "newton_correction_units_abs_a": quantiles([abs(r["newton_correction_units"][0]) for r in ok]),
            "newton_correction_units_abs_b": quantiles([abs(r["newton_correction_units"][1]) for r in ok]),
            "newton_correction_units_abs_T": quantiles([abs(r["newton_correction_units"][2]) for r in ok]),
            "min_pair_distance": quantiles([r["min_pair_distance"] for r in ok]),
            "min_pair_distance_decades": decades([r["min_pair_distance"] for r in ok]),
        })
        hs = [r for r in ok if "halfperiod_speed_max" in r]
        if hs:
            s["halfperiod_speed_max"] = quantiles([r["halfperiod_speed_max"] for r in hs])
            s["halfperiod_position_diff_max_min"] = min(r["halfperiod_position_diff_max"] for r in hs)
    if dbl:
        s.update({
            "closure_double": quantiles([r["closure_double"] for r in dbl]),
            "closure_double_decades": decades([r["closure_double"] for r in dbl]),
            "energy_drift_rel_double": quantiles([r["energy_drift_rel_double"] for r in dbl]),
        })
    s["angular_momentum_abs_max"] = max(abs(r["angular_momentum"]) for r in rows)
    s["com_position_max"] = max(r["com_position_max"] for r in rows)
    s["total_momentum_max"] = max(r["total_momentum_max"] for r in rows)
    ts = [abs(r["Tstar_recomputed"] - r["Tstar_given"]) for r in rows if r["Tstar_given"] is not None]
    if ts:
        s["Tstar_abs_diff_max"] = max(ts)
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true", help="test every record, write validation_all.json")
    ap.add_argument("--procs", type=int, default=6)
    ap.add_argument("--subset", choices=OPEN_SUBSETS, default=None)
    args = ap.parse_args()
    result = {
        "source": loader.SOURCE,
        "created_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "method": {"double": {"integrator": "heyoka.taylor_adaptive + var_ode_sys order 1", "tol": TOL_DOUBLE},
                   "multiprecision": {"integrator": "heyoka.taylor_adaptive, fp_type=heyoka.real",
                                      "prec_bits": PREC, "tol": TOL_MP, "fd_step": FD_STEP},
                   "heyoka": hy.__version__, "numpy": np.__version__, "python": sys.version.split()[0],
                   "seed": SEED, "unit_last_decimal": UNIT,
                   "newton_ok_rule": "closure_after <= max(1e-12, 1e-2 * closure_mp)"},
        "subsets": {}, "records": [],
    }
    subsets = [args.subset] if args.subset else list(OPEN_SUBSETS)
    with mp.get_context("spawn").Pool(args.procs, initializer=_init_worker) as pool:
        for subset in subsets:
            recs = loader.load(subset)
            picks, how = sample(len(recs), args.all)
            t0 = time.perf_counter()
            rows = pool.map(run_record, [recs[k] for k in picks], chunksize=1)
            for k, row in zip(picks, rows):
                row["index_in_subset"] = k
            s = summarise(rows)
            s["sample"] = how
            s["n_records_in_subset"] = len(recs)
            s["wall_s"] = round(time.perf_counter() - t0, 1)
            result["subsets"][subset] = s
            result["records"].extend(rows)
            print(f"== {subset}: tested {s['n_tested']} of {len(recs)} in {s['wall_s']} s; verdicts {s['verdicts']}")
            if "closure_mp" in s:
                for key in ("closure_mp", "ratio_closure_over_rounding_bound", "closure_after_newton",
                            "newton_correction_units_maxabs", "closure_double", "energy_drift_rel_double"):
                    if key in s:
                        print("   %-36s median %.2e  q90 %.2e  max %.2e" % (
                            key, s[key]["median"], s[key]["q90"], s[key]["max"]))
            sys.stdout.flush()
    name = "validation_all.json" if args.all else "validation.json"
    if args.subset:
        name = name.replace(".json", f"_{args.subset}.json")
    with open(os.path.join(HERE, name), "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1)
    print("wrote", os.path.join(HERE, name))


if __name__ == "__main__":
    main()
