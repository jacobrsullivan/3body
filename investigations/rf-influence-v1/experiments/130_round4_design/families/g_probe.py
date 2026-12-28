"""Round 4 design, scout "families": the feasibility probes.
DEVELOPMENT PHASE, BLIND (see f_lib.py): on a probe orbit only the orbit, its linear stability
quantities, the twist status and the scope flags are computed. No neighbour, no sampler draw, no
candidate radius. Every probe orbit is listed (parameters and starting state) in
results/130_round4_design/families/probe_<construction>.jsonl and probe_log.jsonl and is
excluded from any later test set.

Constructions (one seeded list each; the rule of every draw is in the function named):
  pmr   planetary-type prograde mean-motion resonant orbits (star + two light bodies), 2:1, 3:2, 3:1
  coq   co-orbital 1:1 orbits of the quasi-satellite type (star + two light bodies, both on
        eccentric ellipses of one period, apses opposite, same side at t = 0)
  chs   co-orbital horseshoe orbits (star + two very light bodies that exchange places)
  dsr   direct search: Newton from random symmetric starting states, comparable masses, no family

Run from the campaign folder:
    PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/130_round4_design/families/g_probe.py <construction> --workers 4
"""
from __future__ import annotations

import argparse
import json
import math
import time

import numpy as np

import f_lib as F
import g_kepler as G
import g_shoot as S

SEED = 2027012700
N_STREAM = {"pmr": 1, "coq": 2, "chs": 3, "dsr": 4, "ehp": 5}


def rng_of(name):
    return np.random.default_rng([SEED, N_STREAM[name]])


# ------------------------------------------------------------------------------------------------
# pmr: planetary mean-motion resonances
# ------------------------------------------------------------------------------------------------
PMR_REGION = {"resonances": {(2, 1): {"mass": (0.003, 0.03), "n": 16},
                              (3, 1): {"mass": (0.003, 0.03), "n": 16},
                              (3, 2): {"mass": (0.001, 0.006), "n": 12}},
              "abs_eps_in": (0.02, 0.45)}
PMR_START_EPS = 0.05
PMR_STEP = 0.02


def pmr_draws():
    """Per resonance: masses of the two light bodies log-uniform in the range of the resonance
    (star = 1); |eps_in| uniform; the three signs (inner apse at t = 0, outer apse of the starting
    guess, side of the outer body) each +-1 with probability 1/2: the "configuration"."""
    rng = rng_of("pmr")
    out = []
    for (p, q), reg in PMR_REGION["resonances"].items():
        lo, hi = reg["mass"]
        for _ in range(reg["n"]):
            u = rng.random(6)
            m_in = lo * (hi / lo) ** u[0]
            m_out = lo * (hi / lo) ** u[1]
            e = PMR_REGION["abs_eps_in"][0] + u[2] * (PMR_REGION["abs_eps_in"][1] - PMR_REGION["abs_eps_in"][0])
            s_in, s_out, side = (1 if u[3] < 0.5 else -1), (1 if u[4] < 0.5 else -1), (1 if u[5] < 0.5 else -1)
            out.append({"p": p, "q": q, "m_in": float(m_in), "m_out": float(m_out), "eps_in": float(s_in * e),
                        "sign_out": s_out, "side": side})
    return out


def follow(masses, p, q, side, sense, eps_target, eps_start=PMR_START_EPS, step=PMR_STEP,
           starts=(0.02, -0.02, 0.1, -0.1, 0.2, -0.2)):
    """The member with inner signed eccentricity eps_target, reached from eps_start (Newton from
    the two-ellipse guess, outer signed eccentricity tried in the order `starts`) by steps of at
    most `step` in eps_in, a refused step being halved (given up below 1/64 of `step`). A step is
    accepted when Newton converges and the winding numbers are (p, q)."""
    info = {"route": None, "steps": 0, "halvings": 0, "start_eps_out": None, "error": None}
    y = None
    for eo in starts:
        r = G.solve_at(masses, p, q, eps_start, eo, side, sense)
        if r["converged"]:
            d = F.describe(F.start_state(r["y"], masses), masses, r["y"][3], r["y"][4], n=768)
            if G.winding_ok(d, p, q, sense):
                y, info["start_eps_out"] = r["y"], eo
                break
    if y is None:
        info["error"] = "no start"
        return None, info
    eps, h = eps_start, step
    sgn = 1.0 if eps_target >= eps_start else -1.0
    while abs(eps_target - eps) > 1e-12:
        e_new = eps + sgn * min(h, abs(eps_target - eps))
        w_in = math.sqrt((masses[1] + masses[2]) * (1.0 + e_new))
        r = F.solve_sym(y, masses, [F.pin_inner_speed(masses, w_in)], max_iter=25)
        ok = r["converged"]
        if ok:
            d = F.describe(F.start_state(r["y"], masses), masses, r["y"][3], r["y"][4], n=768)
            ok = G.winding_ok(d, p, q, sense) and (r["y"][0] - masses[1] / (masses[1] + masses[2])) * side > 0
        if ok:
            y, eps = r["y"], e_new
            info["steps"] += 1
            h = min(step, h * 2.0)
        else:
            h *= 0.5
            info["halvings"] += 1
            if h < step / 64.0:
                info["error"] = "stopped at eps_in = %.4f" % eps
                return None, info
    info["route"] = "followed"
    return y, info


def pmr_build(d, rid):
    """Tried in this order, the first member found is taken: Newton from the two-ellipse guess at
    the target eps_in itself; then a start at |eps_in| = 0.1, 0.2, 0.3, 0.05 (sign of the target)
    followed to the target. The outer signed eccentricity of every guess has the drawn sign and
    the sizes 0.02, 0.1, 0.2, 0.35 in turn."""
    masses = (d["m_out"], d["m_in"], 1.0)
    starts = tuple(d["sign_out"] * v for v in (0.02, 0.1, 0.2, 0.35))
    sgn = 1.0 if d["eps_in"] > 0 else -1.0
    tried = []
    for e0 in (abs(d["eps_in"]), 0.1, 0.2, 0.3, 0.05):
        y, info = follow(masses, d["p"], d["q"], d["side"], +1, d["eps_in"], eps_start=sgn * e0, starts=starts)
        tried.append((e0, info["error"]))
        if y is not None:
            info["route"] = "direct" if e0 == abs(d["eps_in"]) else "followed from |eps_in| = %g" % e0
            info["tried"] = tried
            return masses, y, info
    return masses, None, {"route": None, "error": "no member: " + "; ".join("%g: %s" % t for t in tried)}


# ------------------------------------------------------------------------------------------------
# coq: co-orbital, quasi-satellite type
# ------------------------------------------------------------------------------------------------
COQ_REGION = {"m_a": (0.005, 0.05), "m_b": (0.005, 0.05), "abs_eps_in": (0.25, 0.60), "n": 40}


def coq_draws():
    rng = rng_of("coq")
    out = []
    for _ in range(COQ_REGION["n"]):
        u = rng.random(4)
        lo, hi = COQ_REGION["m_a"]
        m_a = lo * (hi / lo) ** u[0]
        m_b = lo * (hi / lo) ** u[1]
        e = COQ_REGION["abs_eps_in"][0] + u[2] * (COQ_REGION["abs_eps_in"][1] - COQ_REGION["abs_eps_in"][0])
        sgn = 1 if u[3] < 0.5 else -1
        out.append({"p": 1, "q": 1, "m_in": float(m_a), "m_out": float(m_b), "eps_in": float(sgn * e), "side": 1})
    return out


def _coq_ok(masses, y, eps_in):
    ds = F.describe(F.start_state(y, masses), masses, y[3], y[4], n=768)
    return bool(G.winding_ok(ds, 1, 1, +1) and G.eps_out_of(y, masses) * eps_in < 0 and ds["d_min_over_d_max"] > 0.1)


def coq_build(d, rid):
    """Two ellipses of one period with opposite signed eccentricities (body 2 at one apse, body
    1 at the other kind of apse, on the same side of the star). Tried in this order, the first
    member found is taken: Newton from the guess at the target eps_in with the outer signed
    eccentricity -eps_in shifted by 0, +-0.03, +-0.08, +-0.15, +-0.25; then a start at
    |eps_in| = 0.4, 0.5, 0.3 (sign of the target) followed to the target."""
    masses = (d["m_out"], d["m_in"], 1.0)
    shifts = (0.0, 0.03, -0.03, 0.08, -0.08, 0.15, -0.15, 0.25, -0.25)
    sgn = 1.0 if d["eps_in"] > 0 else -1.0
    tried = []
    for e0 in (abs(d["eps_in"]), 0.4, 0.5, 0.3):
        starts = tuple(-sgn * e0 + de for de in shifts)
        y, info = follow(masses, 1, 1, +1, +1, d["eps_in"], eps_start=sgn * e0, starts=starts)
        tried.append((e0, info["error"]))
        if y is not None and _coq_ok(masses, y, d["eps_in"]):
            info["route"] = "direct" if e0 == abs(d["eps_in"]) else "followed from |eps_in| = %g" % e0
            return masses, y, info
        if y is not None:
            tried[-1] = (e0, "another kind of orbit")
    return masses, None, {"route": None, "error": "no member: " + "; ".join("%g: %s" % t for t in tried)}


# ------------------------------------------------------------------------------------------------
# chs: co-orbital, horseshoe type
# ------------------------------------------------------------------------------------------------
CHS_REGION = {"mu_a": (3e-5, 3e-4), "mu_b": (3e-5, 3e-4), "c": (0.15, 0.60), "n": 32}


def chs_draws():
    rng = rng_of("chs")
    out = []
    for _ in range(CHS_REGION["n"]):
        u = rng.random(3)
        lo, hi = CHS_REGION["mu_a"]
        a = lo * (hi / lo) ** u[0]
        b = lo * (hi / lo) ** u[1]
        c = CHS_REGION["c"][0] + u[2] * (CHS_REGION["c"][1] - CHS_REGION["c"][0])
        out.append({"mu_in": float(a), "mu_out": float(b), "c": float(c), "delta": float(c * (a + b) ** (1.0 / 3.0))})
    return out


def chs_build(d, rid):
    """Start in opposition (star between the two light bodies), body 2 at distance 1, body 1 at
    distance 1 + delta, both with the speed of a circular orbit; the syzygy of smallest defect
    among the first two with the star in the middle gives the guess; Newton with x1 pinned."""
    masses = (d["mu_out"], d["mu_in"], 1.0)
    x1 = -(1.0 + d["delta"])
    w2 = math.sqrt(1.0 + d["mu_in"])
    w1 = -math.sqrt((1.0 + d["mu_out"]) / abs(x1))
    y3 = S.from_relative(masses, x1, w1, w2)
    info = {"route": "shooting", "error": None}
    state = F.start_state(np.array([y3[0], y3[1], y3[2], 1.0]), masses)
    grid, arr = S.path(state, masses, 1500.0, 0.05)
    if grid is None:
        info["error"] = "integration given up"
        return masses, None, info
    sz = [z for z in S.syzygies(grid, arr, masses, 3.0) if z[3] == 2]
    info["first_syzygies"] = [(round(z[0], 2), round(z[1], 4)) for z in sz[:3]]
    if not sz:
        info["error"] = "no syzygy with the star in the middle before t = 1500"
        return masses, None, info
    t, _defect, ang, _ = sz[0]
    r = F.solve_sym(np.array([y3[0], y3[1], y3[2], 2.0 * t, 2.0 * ang]), masses, [F.pin(0, x1)], max_iter=120,
                    max_rel_step=0.02)
    if not r["converged"]:
        info["error"] = "Newton: residual %.1e after %d iterations" % (r["residual"], r["iters"])
        return masses, None, info
    y = r["y"]
    ds = F.describe(F.start_state(y, masses), masses, y[3], y[4], n=4096)
    w = ds["winding"]["pair12"]                 # pair (1, 2): the two light bodies; third body: the star
    info["light_pair_turns"], info["star_turns"] = w["inner_turns"], w["outer_turns"]
    # a horseshoe: the two light bodies never pass each other (their longitudes differ by one turn less
    # over the period: the relative angle swings and does not circulate)
    rel = abs(ds["winding"]["pair13"]["inner_turns"] - ds["winding"]["pair23"]["inner_turns"])
    info["relative_circulation_turns"] = rel
    if rel > 0.5:
        info["error"] = "not a horseshoe: the light bodies circulate past each other (%.2f turns)" % rel
        return masses, None, info
    return masses, y, info


# ------------------------------------------------------------------------------------------------
# dsr: direct search
# ------------------------------------------------------------------------------------------------
DSR_REGION = {"mass": (0.1, 1.0), "r_out": (0.4, 5.0), "eps": (-0.6, 0.6), "n_draws": 400, "tmax": 80.0}


def dsr_draws():
    rng = rng_of("dsr")
    out = []
    for i in range(DSR_REGION["n_draws"]):
        u = rng.random(8)
        lo, hi = DSR_REGION["mass"]
        m = [lo * (hi / lo) ** u[k] for k in range(3)]
        lo, hi = DSR_REGION["r_out"]
        r_out = lo * (hi / lo) ** u[3]
        e_in = DSR_REGION["eps"][0] + u[4] * (DSR_REGION["eps"][1] - DSR_REGION["eps"][0])
        e_out = DSR_REGION["eps"][0] + u[5] * (DSR_REGION["eps"][1] - DSR_REGION["eps"][0])
        out.append({"draw": i, "masses": [float(x) for x in m], "r_out": float(r_out), "eps_in": float(e_in),
                    "eps_out": float(e_out), "side": 1 if u[6] < 0.5 else -1, "sense": 1 if u[7] < 0.5 else -1})
    return out


def dsr_start(d):
    m1, m2, m3 = d["masses"]
    m23, M = m2 + m3, m1 + m2 + m3
    w_in = math.sqrt(m23 * (1.0 + d["eps_in"]))
    W = d["sense"] * d["side"] * math.sqrt(M * (1.0 + d["eps_out"]) / d["r_out"])
    x1 = m2 / m23 + d["side"] * d["r_out"]
    v1 = W * m23 / M
    v2 = -m1 * v1 / m23 + m3 / m23 * w_in
    return np.array([x1, v1, v2])


def dsr_build(d, rid):
    """The converged solution reached from the syzygy of smallest defect (theta pinned at the
    guess); of two converged solutions the one with the shorter period."""
    masses = tuple(d["masses"])
    y3 = dsr_start(d)
    if abs(y3[0]) < 0.05 or abs(y3[0] - 1.0) < 0.05:
        return masses, None, {"route": "shooting", "error": "start too close to a collision"}
    sols, info = S.shoot(masses, y3, DSR_REGION["tmax"], dt=0.02, t_min=0.5, max_defect=0.25, n_best=2)
    info["route"], info["error"] = "shooting", None
    if not sols:
        info["error"] = "no converged solution (best defect %s)" % info.get("best_defect")
        return masses, None, info
    r = min(sols, key=lambda s: s["y"][3])
    info["guess_defect"], info["shift_of_start"] = r["guess_defect"], float(np.max(np.abs(r["y"][:3] - y3)))
    return masses, r["y"], info


# ------------------------------------------------------------------------------------------------
# ehp: eccentric hierarchical prograde orbits, comparable masses (resonances n : 1)
# ------------------------------------------------------------------------------------------------
EHP_REGION = {"q_in": (0.2, 1.0), "q_out": (0.2, 1.0), "abs_eps_in": (0.05, 0.45),
              "resonances": ((3, 1), (4, 1), (5, 1)), "n_per_resonance": 12}


def ehp_draws():
    """q_in = m2 / m3 and q_out = m1 / (m2 + m3) uniform (m3 = 1); |eps_in| uniform; the three
    signs of the configuration each +-1 with probability 1/2 (as in pmr_draws)."""
    rng = rng_of("ehp")
    out = []
    for (p, q) in EHP_REGION["resonances"]:
        for _ in range(EHP_REGION["n_per_resonance"]):
            u = rng.random(6)
            q_in = EHP_REGION["q_in"][0] + u[0] * (EHP_REGION["q_in"][1] - EHP_REGION["q_in"][0])
            q_out = EHP_REGION["q_out"][0] + u[1] * (EHP_REGION["q_out"][1] - EHP_REGION["q_out"][0])
            e = EHP_REGION["abs_eps_in"][0] + u[2] * (EHP_REGION["abs_eps_in"][1] - EHP_REGION["abs_eps_in"][0])
            s_in, s_out, side = (1 if u[3] < 0.5 else -1), (1 if u[4] < 0.5 else -1), (1 if u[5] < 0.5 else -1)
            out.append({"p": p, "q": q, "q_in": float(q_in), "q_out": float(q_out), "m_in": float(q_in),
                        "m_out": float(q_out * (1.0 + q_in)), "eps_in": float(s_in * e), "sign_out": s_out, "side": side})
    return out


BUILD = {"pmr": (pmr_draws, pmr_build), "coq": (coq_draws, coq_build), "chs": (chs_draws, chs_build),
         "dsr": (dsr_draws, dsr_build), "ehp": (ehp_draws, pmr_build)}


# ------------------------------------------------------------------------------------------------
def work(item):
    name, i, d = item["name"], item["i"], item["d"]
    rid = "r4probe-%s-%03d" % (name, i)
    t0 = time.process_time()
    out = {"id": rid, "construction": name, "draw": d, "built": False}
    try:
        masses, y, info = BUILD[name][1](d, rid)
        out["build_info"] = info
        out["cpu_build"] = time.process_time() - t0
        if y is None:
            return json.loads(json.dumps(out, default=F._js))
        rec = F.make_record(rid, "r4probe_" + name, masses, y, {"construction": name, "draw": d})
        clo = F.closure(rec)
        n = 4096 if name == "chs" else 1536
        ds = F.describe(F.start_state(y, masses), masses, y[3], y[4], n=n)
        out.update({"built": True, "y": [float(v) for v in y], "masses": list(masses), "closure": clo,
                    "eps_in_found": G.eps_in_of(y, masses), "eps_out_found": G.eps_out_of(y, masses),
                    "describe": ds, "q0": rec["q0"], "v0": rec["v0"]})
        out["closed"] = bool(clo <= F.CLOSURE_MAX)
        if item.get("blind", True) and out["closed"]:
            out["blind"] = F.blind_row(rec)
    except Exception as exc:  # noqa: BLE001
        out["error"] = repr(exc)[:300]
    out["cpu_total"] = time.process_time() - t0
    return json.loads(json.dumps(out, default=F._js))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("construction", choices=sorted(BUILD))
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--max-blind", type=int, default=0, help="dsr: stop the blind stage after this many built orbits")
    a = ap.parse_args()
    name = a.construction
    draws = BUILD[name][0]()
    if a.limit:
        draws = draws[:a.limit]
    t0 = time.time()
    if name == "dsr":
        # stage 1: build only (cheap); stage 2: blind preparation of the earliest built, distinct orbits
        built = F.run_pool(work, [{"name": name, "i": i, "d": d, "blind": False} for i, d in enumerate(draws)], a.workers)
        keep, seen = [], []
        for r in built:
            if not r.get("built") or r["closure"] > F.CLOSURE_MAX:
                continue
            key = np.array(r["masses"] + [r["y"][3] * abs(r["y"][0]) ** -1.5, r["describe"]["d_min_over_d_max"]])
            if any(np.max(np.abs(key - k)) < 1e-6 for k in seen):
                continue
            seen.append(key)
            keep.append(r["id"])
        if a.max_blind:
            keep = keep[:a.max_blind]
        again = F.run_pool(work, [{"name": name, "i": i, "d": d, "blind": True} for i, d in enumerate(draws)
                                  if "r4probe-%s-%03d" % (name, i) in set(keep)], a.workers)
        byid = {r["id"]: r for r in again}
        rows = [byid.get(r["id"], r) for r in built]
    else:
        rows = F.run_pool(work, [{"name": name, "i": i, "d": d} for i, d in enumerate(draws)], a.workers)
    F.OUT.mkdir(parents=True, exist_ok=True)
    with open(F.OUT / ("probe_%s.jsonl" % name), "w") as fh:
        for r in rows:
            fh.write(json.dumps(r, default=F._js) + "\n")
    with open(F.PROBE_LOG, "a") as fh:
        for r in rows:
            if r.get("blind"):
                b = dict(r["blind"])
                b["tag"], b["q0"], b["v0"] = "probe_" + name, r["q0"], r["v0"]
                fh.write(json.dumps(b, default=F._js) + "\n")
    nb = sum(1 for r in rows if r.get("built"))
    print("%s: %d draws, %d built, %d with blind rows, wall %.0f s" % (name, len(rows), nb, sum(1 for r in rows if r.get("blind")), time.time() - t0))
    for r in rows:
        if r.get("blind"):
            print(F.short(r["blind"]))
        elif not r.get("built"):
            print(r["id"], "| not built |", ((r.get("build_info") or {}).get("error") or r.get("error") or "")[:200])
        else:
            print(r["id"], "| built, closure %.1e above the bound: no blind row" % r["closure"])


if __name__ == "__main__":
    main()
