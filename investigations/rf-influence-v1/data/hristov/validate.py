#!/usr/bin/env python
"""Numerical confirmation of the parametrisation of the Sofia (Hristov et al.) databases.

Two tests, both written to validation.json next to this file:

1. T* test (EVERY record): recompute the scale-invariant period T* = T |E|^(3/2) with mpmath
   from the starting state implied by the loader's parametrisation and compare with the
   fourth column of the source row.  E involves the positions and velocities of all three
   bodies, so agreement to the full number of digits confirms masses, positions, velocity
   rule and the meaning of columns 3 and 4.

2. Closure test (sample: first 5, last 5 and 30 random records of every subset, fixed seed):
   integrate one stated period with heyoka's adaptive Taylor integrator
     (a) in double precision, tol 1e-18, from the floats the loader returns, and
     (b) when (a) does not close below 1e-10 (unstable or very long orbits): in MPFR
         multiprecision (heyoka.real) from the original decimal strings, raising the
         working precision on a ladder until the orbit closes to < 1e-20,
   and report  max |state(T) - state(0)|  over the 12 position and velocity components,
   the energy, its drift, and the angular momentum.  relative_rotation is 0 for every
   record, so nothing has to be undone.

Usage:  python validate.py [--workers N] [--subsets a,b,...] [--no-mp] [--mp-all] [--max-mp-steps N]
        (finished records are checkpointed in validation_checkpoint.jsonl and reused)
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import sys
import time
from datetime import datetime, timezone
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import loader as L  # noqa: E402

# Lock-box subsets (tier "lockbox" in rfi.catalog.TIERS) are not validated here before their
# opening (notes/11_completeness_review.md, finding 2b): closure_one() below copies each record's
# multiplier, stability class and flag into the output. The outputs of the run of 24 December
# 2026, which covered one lock-box subset, lie in sealed/ (data/SEALED_FILES.md).
sys.path.insert(0, os.path.join(HERE, "..", "..", "src"))
from rfi import catalog as _catalog  # noqa: E402   (only the tier table is used)

LOCKBOX = sorted(s for (src, s), t in _catalog.TIERS.items() if src == "hristov" and t == "lockbox")

SEED = 20261224
N_HEAD, N_TAIL, N_RANDOM = 5, 5, 30
DOUBLE_TOL = 1e-18
# multiprecision ladder: (tolerance digits, mantissa bits)
LADDER = [(30, 128), (40, 168), (70, 268), (100, 368), (140, 500)]
MP_CLOSED = 1e-20
# a record whose double-precision run already closes below this is not re-run in
# multiprecision unless --mp-all is given (the double run is then the confirmation)
DOUBLE_CONFIRMED = 1e-10


def sample_indices(n):
    if n <= N_HEAD + N_TAIL + N_RANDOM:
        return list(range(n))
    rng = random.Random(SEED)
    mid = rng.sample(range(N_HEAD, n - N_TAIL), N_RANDOM)
    return list(range(N_HEAD)) + sorted(mid) + list(range(n - N_TAIL, n))


def digits_of(s):
    mant = s.lower().split("e")[0].replace("-", "").replace("+", "").replace(".", "").lstrip("0")
    return len(mant)


# ----------------------------------------------------------------------------- T* test
def tstar_check(recs):
    import mpmath as mp

    worst = 0.0
    worst_id = None
    nd_min = 10**9
    n_bad = 0
    bad = []
    for r in recs:
        s = r["ic_strings"]
        nd = min(digits_of(s["T"]), digits_of(s["T_star"]))
        nd_min = min(nd_min, nd)
        with mp.workdps(nd + 30):
            T, Ts = mp.mpf(s["T"]), mp.mpf(s["T_star"])
            if s["parametrisation"] == "euler_half_twist":
                vx, vy = mp.mpf(s["vx"]), mp.mpf(s["vy"])
                # kinetic: (2 + 4)/2 (vx^2+vy^2); potential: -(1/1 + 1/1 + 1/2)
                E = -mp.mpf(5) / 2 + 3 * (vx * vx + vy * vy)
            else:
                x, y = mp.mpf(s["x"]), mp.mpf(s["y"])
                h = mp.mpf(1) / 2
                E = -1 - 1 / mp.sqrt((x + h) ** 2 + y * y) - 1 / mp.sqrt((x - h) ** 2 + y * y)
            rel = abs(T * abs(E) ** (mp.mpf(3) / 2) - Ts) / Ts
            relf = float(rel)
            # a row passes if T* is reproduced to all but the last 3 printed digits
            if relf > 10.0 ** (-(nd - 3)):
                n_bad += 1
                if len(bad) < 20:
                    bad.append({"id": r["id"], "rel_diff": relf, "digits": nd})
            if relf > worst:
                worst, worst_id = relf, r["id"]
    return {
        "n": len(recs),
        "min_digits_given": nd_min,
        "max_rel_diff": worst,
        "max_rel_diff_id": worst_id,
        "n_fail": n_bad,
        "first_failures": bad,
        "pass_rule": "rel diff <= 10^-(digits-3), digits = shorter of the T and T* strings",
    }


# ------------------------------------------------------------------------ closure test
def closure_one(job):
    import numpy as np
    import heyoka as hy
    import nbody_util as U

    rec, do_mp, max_mp_steps, mp_all = job
    out = {
        "id": rec["id"],
        "period": rec["period"],
        "T_star": rec["given"]["T_star"],
        "parametrisation": rec["ic_strings"]["parametrisation"],
        "given_max_abs_multiplier": rec["derived"].get("max_abs_multiplier"),
        "given_stability_class": rec["derived"].get("stability_class"),
        "given_linearly_stable": rec["given"].get("linearly_stable"),
    }
    s0 = U.state_from_record(rec)
    t0 = time.time()
    sT, steps, outcome = U.integrate_double(s0, rec["period"], tol=DOUBLE_TOL)
    out["double"] = {
        "closure": float(np.max(np.abs(sT - s0))),
        "closure_pos": float(np.max(np.abs(sT[:6] - s0[:6]))),
        "closure_vel": float(np.max(np.abs(sT[6:] - s0[6:]))),
        "steps": steps,
        "outcome": outcome,
        "energy0": float(U.energy(s0)),
        "energy_drift": float(U.energy(sT) - U.energy(s0)),
        "angular_momentum0": float(U.angular_momentum(s0)),
        "angular_momentum_T": float(U.angular_momentum(sT)),
        "linear_momentum0": [float(c) for c in U.linear_momentum(s0)],
        "centre_of_mass0": [float(sum(s0[0:6:2]) / 3), float(sum(s0[1:6:2]) / 3)],
        "seconds": time.time() - t0,
    }
    cd0 = out["double"]["closure"]
    out["double"]["confirmed"] = bool(math.isfinite(cd0) and cd0 < DOUBLE_CONFIRMED)
    if not do_mp or (out["double"]["confirmed"] and not mp_all):
        return out
    strs, T_str = L.state_strings(rec)
    nd_ic = min(digits_of(v) for k, v in rec["ic_strings"].items() if k in ("vx", "vy", "x", "y", "T"))
    # first rung of the ladder: estimate the error amplification over one period from the
    # double run (closure / 1e-16) when that run stayed near the orbit, else from the
    # published largest multiplier (times 1e6 for non-normal growth), else assume 1e40.
    cd = out["double"]["closure"]
    lam = out["given_max_abs_multiplier"]
    if math.isfinite(cd) and cd < 1e-3:
        amp = max(cd / 1e-16, 1.0)
    elif lam:
        amp = lam * 1e3
    else:
        amp = 1e22
    need = 22 + math.log10(amp)
    out["mp_amplification_estimate"] = amp
    tries = []
    for tol_digits, prec in LADDER:
        if tol_digits < need and (tol_digits, prec) != LADDER[-1]:
            continue
        if tries and tol_digits > nd_ic + 15:  # no point working far beyond the given digits
            break
        t0 = time.time()
        st0, stT, msteps, order, outcome = U.integrate_real(strs, T_str, prec, tol_digits, max_mp_steps)
        d = stT - st0
        clo = float(max(abs(v) for v in d))
        e0 = U.energy_real(st0, prec)
        eT = U.energy_real(stT, prec)
        res = {
            "tol_digits": tol_digits,
            "prec_bits": prec,
            "closure": clo,
            "closure_pos": float(max(abs(v) for v in d[:6])),
            "closure_vel": float(max(abs(v) for v in d[6:])),
            "steps": msteps,
            "taylor_order": order,
            "outcome": outcome,
            "energy0": float(e0),
            "energy_drift": float(eT - e0),
            "angular_momentum_T": float(U.angular_momentum(stT)),
            "seconds": time.time() - t0,
        }
        tries.append(res)
        if clo < MP_CLOSED or "time_limit" not in outcome:
            break
    out["mp"] = dict(tries[-1])
    out["mp"]["ic_digits"] = nd_ic
    out["mp"]["ladder_closures"] = [[t["tol_digits"], t["closure"]] for t in tries]
    out["mp"]["closed"] = bool(tries[-1]["closure"] < MP_CLOSED and "time_limit" in tries[-1]["outcome"])
    return out


def finite(xs):
    return [x for x in xs if x is not None and math.isfinite(x)]


def clean(o):
    """NaN / inf are not valid JSON: store them as None."""
    if isinstance(o, float):
        return o if math.isfinite(o) else None
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    return o


def quantiles(xs):
    xs = sorted(finite(xs))
    if not xs:
        return {}
    q = lambda p: xs[min(len(xs) - 1, int(round(p * (len(xs) - 1))))]
    return {"min": xs[0], "q25": q(0.25), "median": q(0.5), "q75": q(0.75), "q90": q(0.9), "max": xs[-1]}


def decade_hist(xs):
    h = {}
    for x in xs:
        if x is None or not math.isfinite(x):
            k = "not finite"
        elif x <= 0:
            k = "0"
        else:
            k = f"1e{math.floor(math.log10(x)):+d}"
        h[k] = h.get(k, 0) + 1
    order = lambda kv: 1e300 if kv[0] == "not finite" else (0.0 if kv[0] == "0" else float(kv[0]))
    return dict(sorted(h.items(), key=order))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    ap.add_argument("--subsets", default=",".join(
        s for s in L.PRIMARY_SUBSETS + ["euler421562"] if s not in LOCKBOX))
    ap.add_argument("--no-mp", action="store_true")
    ap.add_argument("--max-mp-steps", type=int, default=150000, help="step cap of one multiprecision run")
    ap.add_argument("--mp-all", action="store_true", help="multiprecision run also for records that close in double")
    ap.add_argument("--checkpoint", default=os.path.join(HERE, "validation_checkpoint.jsonl"),
                    help="finished records are appended here and reused on the next start")
    ap.add_argument("--out", default=os.path.join(HERE, "validation.json"))
    args = ap.parse_args()
    refused = [s for s in args.subsets.split(",") if s in LOCKBOX]
    if refused:
        sys.exit(f"REFUSED: {', '.join(refused)}: lock-box subset(s); this script stores stability "
                 "fields of every record it samples (PROTOCOL.md section 4; data/SEALED_FILES.md).")

    import heyoka as hy
    import numpy as np
    import mpmath

    t_start = time.time()
    result = {
        "meta": {
            "created_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "python": sys.version.split()[0],
            "heyoka": hy.__version__,
            "numpy": np.__version__,
            "mpmath": mpmath.__version__,
            "seed": SEED,
            "sample_rule": f"first {N_HEAD}, last {N_TAIL}, {N_RANDOM} random (random.Random(seed).sample over the rows in between)",
            "double_tol": DOUBLE_TOL,
            "mp_ladder_tol_digits_and_bits": LADDER,
            "mp_rule": f"multiprecision run only if the double closure is >= {DOUBLE_CONFIRMED:g} or not finite (unless --mp-all); first rung from an amplification estimate; next rung while closure >= {MP_CLOSED:g}",
            "mp_all": args.mp_all,
            "max_mp_steps": args.max_mp_steps,
            "mp_closed_threshold": MP_CLOSED,
            "closure_definition": "max over the 12 components of |state(T) - state(0)|, positions and velocities, no rotation undone (relative_rotation = 0)",
        },
        "tstar_check": {},
        "closure": {},
    }
    jobs = []
    for name in args.subsets.split(","):
        recs = L.load(name)
        t0 = time.time()
        result["tstar_check"][name] = tstar_check(recs)
        tc = result["tstar_check"][name]
        print(f"[T*] {name:16s} n={tc['n']:6d} digits>={tc['min_digits_given']:3d} max rel diff={tc['max_rel_diff']:.2e} fails={tc['n_fail']} ({time.time()-t0:.0f}s)", flush=True)
        idx = sample_indices(len(recs))
        result["closure"][name] = {"n_records": len(recs), "sample_rows_1based": [i + 1 for i in idx]}
        for i in idx:
            jobs.append((name, (recs[i], not args.no_mp, args.max_mp_steps, args.mp_all)))
        del recs
    # reuse finished records from an interrupted run (same settings only)
    settings = {"no_mp": args.no_mp, "mp_all": args.mp_all, "max_mp_steps": args.max_mp_steps,
                "ladder": LADDER, "double_tol": DOUBLE_TOL, "seed": SEED}
    done = {}
    if os.path.exists(args.checkpoint):
        for line in open(args.checkpoint):
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("settings") == json.loads(json.dumps(settings)):
                done[d["result"]["id"]] = d["result"]
    name_of = {j[1][0]["id"]: j[0] for j in jobs}
    todo = [j for j in jobs if j[1][0]["id"] not in done]
    todo.sort(key=lambda j: j[1][0]["period"])  # short orbits first
    print(f"closure jobs: {len(jobs)} ({len(done)} reused from checkpoint) on {args.workers} workers", flush=True)
    by = {}
    for rid, res in done.items():
        if rid in name_of:
            by.setdefault(name_of[rid], []).append(res)
    with Pool(args.workers) as pool, open(args.checkpoint, "a") as ck:
        for k, res in enumerate(pool.imap_unordered(closure_one, [j[1] for j in todo], chunksize=1)):
            res = clean(res)
            by.setdefault(name_of[res["id"]], []).append(res)
            ck.write(json.dumps({"settings": settings, "result": res}) + "\n")
            ck.flush()
            if (k + 1) % 20 == 0:
                print(f"  {k+1}/{len(todo)} done, {time.time()-t_start:.0f}s", flush=True)
    for name, lst in by.items():
        lst.sort(key=lambda r: r["id"])
        dbl = [r["double"]["closure"] for r in lst]
        confirmed = [
            r for r in lst
            if r["double"].get("confirmed") or ("mp" in r and r["mp"].get("closed"))
        ]
        summ = {
            "n_sampled": len(lst),
            "n_closure_confirmed": len(confirmed),
            "not_confirmed_ids": [r["id"] for r in lst if r not in confirmed],
            "confirmed_rule": f"double closure < {DOUBLE_CONFIRMED:g}, or multiprecision closure < {MP_CLOSED:g} with the end time reached",
            "double_n_confirmed": sum(1 for r in lst if r["double"].get("confirmed")),
            "double_closure_quantiles": quantiles(dbl),
            "double_closure_decades": decade_hist(dbl),
            "double_n_below_1e-6": sum(1 for x in finite(dbl) if x < 1e-6),
            "double_n_not_finite": len(dbl) - len(finite(dbl)),
            "double_max_abs_energy_drift": max(finite([abs(r["double"]["energy_drift"] or float("nan")) for r in lst]), default=None),
            "double_max_abs_angular_momentum": max(
                finite([abs(r["double"]["angular_momentum0"] or 0.0) for r in lst] + [abs(r["double"]["angular_momentum_T"] or float("nan")) for r in lst]),
                default=None,
            ),
            "double_max_abs_centre_of_mass0": max(max(abs(c) for c in r["double"]["centre_of_mass0"]) for r in lst),
            "double_max_abs_linear_momentum0": max(max(abs(c) for c in r["double"]["linear_momentum0"]) for r in lst),
        }
        mp_done = [r for r in lst if "mp" in r and r["mp"].get("closure") is not None]
        mp_failed = [r["id"] for r in lst if "mp" in r and r["mp"].get("closure") is None]
        summ["mp_run_but_no_finite_closure_ids"] = mp_failed
        if mp_done:
            mpc = [r["mp"]["closure"] for r in mp_done]
            summ.update(
                {
                    "mp_n_run": len(mp_done),
                    "mp_n_closed_below_1e-20": sum(1 for r in mp_done if r["mp"]["closed"]),
                    "mp_not_closed_ids": [r["id"] for r in mp_done if not r["mp"]["closed"]],
                    "mp_closure_quantiles": quantiles(mpc),
                    "mp_closure_decades": decade_hist(mpc),
                    "mp_tol_digits_used": {str(d): sum(1 for r in mp_done if r["mp"]["tol_digits"] == d) for d, _ in LADDER},
                    "mp_outcomes": {o: sum(1 for r in mp_done if r["mp"]["outcome"] == o) for o in {r["mp"]["outcome"] for r in mp_done}},
                    "mp_max_abs_energy_drift": max(finite([abs(r["mp"]["energy_drift"]) for r in mp_done]), default=None),
                    "mp_max_abs_angular_momentum_T": max(finite([abs(r["mp"]["angular_momentum_T"]) for r in mp_done]), default=None),
                }
            )
        result["closure"][name]["summary"] = summ
        result["closure"][name]["records"] = lst
        print(f"[closure] {name}: {json.dumps({k: v for k, v in summ.items() if 'quantiles' not in k})}", flush=True)
    result["meta"]["wall_seconds"] = time.time() - t_start
    with open(args.out, "w") as fh:
        json.dump(clean(result), fh, indent=1, allow_nan=False)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
