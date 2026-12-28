"""Labeller B: precision ladder, error estimate and verdict for one planar catalogue record.

Rung 0  double precision, SciPy DOP853, two tolerance settings (DP_RUNS).
Rung r >= 1  fixed-point Taylor integrator at two (precision, tolerance) settings (MP_RUNGS),
        both shifted by the size of the variational matrix found so far:
            tol = tol_base * 2^-L,   p = p_base + 2 L,   L = log2 max |Phi|.

For each rung, with a = looser run and b = tighter run:
    margin      = margin(b)
    margin_err  = max( |margin(a) - margin(b)|,           two tolerances / precisions
                       recip_margin_spread(b),            margin change when c3 replaces c1
                       reduction_spread(b),               |margin(reduced) - margin(trace subtraction)|
                       roundoff_floor(b) )                16 eps max(1,|M4|)  (squared if |A| > 4)
The last three terms vanish for an exactly closed orbit in exact arithmetic; they measure how
much the answer depends on the way a non-closed catalogue state is handled.
    followed    = closure_cart(b) <= CLOSURE_GATE
    verdict     = "stable"    if followed and margin >  K_SIGMA * margin_err
                  "unstable"  if followed and margin < -K_SIGMA * margin_err
                  "undecided" otherwise
("stable" / "unstable" always mean linearly stable / linearly unstable for in-plane
perturbations, in the sense of PROTOCOL.md section 2.)  The ladder climbs while the verdict is
undecided, and stops early when a rung did not shrink margin_err by a factor 10 (the catalogue
state, not the arithmetic, is then the limit) or when a time budget is exhausted.
"""
from __future__ import annotations

import math
import time
from fractions import Fraction

from . import dp853, jacobi, reduce, taylor_fp

K_SIGMA = 10.0
CLOSURE_GATE = 1e-6
DP_RUNS = [{"rtol": 1e-12, "atol": 1e-14}, {"rtol": 3e-14, "atol": 1e-15}]
MP_RUNGS = {
    1: [{"p": 128, "tol": 1e-18}, {"p": 160, "tol": 1e-24}],
    2: [{"p": 192, "tol": 1e-32}, {"p": 224, "tol": 1e-38}],
    3: [{"p": 320, "tol": 1e-56}, {"p": 352, "tol": 1e-64}],
}

_SCALARS = ("sin_angle_time_rotation", "closure_jacobi", "closure_cart", "dE_rel", "dL", "sympl8", "M8_norm",
            "fix_time", "fix_rot", "homographic_residual", "A", "B", "D", "s1", "s2", "sD", "margin",
            "sympl4", "M4_norm", "recip_c3", "recip_det", "recip_margin_spread", "recip_rho_spread",
            "roundoff_floor", "leak", "xcheck_margin", "trace_sub_margin")


def _f(x):
    if x is None:
        return None
    try:
        return float(x)
    except OverflowError:
        return math.copysign(math.inf, x)


def _pack(a, strfun=None):
    """Analysis dict -> JSON-able dict (floats; plus decimal strings when strfun is given)."""
    out = {k: _f(a[k]) for k in _SCALARS if k in a}
    out["branch"] = a["branch"]
    out["active_term"] = a["active_term"]
    out["rho"] = [[_f(re), _f(im)] for re, im in a["rho"]]
    out["charpoly"] = [_f(x) for x in a["charpoly"]]
    out["spectral_radius"] = reduce.spectral_radius(a["rho"])
    out["trace_sub_rho"] = [[_f(re), _f(im)] for re, im in a["trace_sub_rho"]]
    if "xcheck_branch" in a:
        out["xcheck_branch"] = a["xcheck_branch"]
        out["xcheck_rho"] = [[_f(re), _f(im)] for re, im in a["xcheck_rho"]]
    if strfun is not None:
        out["margin_str"] = strfun(a["margin"])
        out["rho_str"] = [[strfun(re), strfun(im)] for re, im in a["rho"]]
        out["A_str"], out["B_str"] = strfun(a["A"]), strfun(a["B"])
    return out


def run_dp(rec, rtol, atol):
    m = [float(x) for x in rec["masses"]]
    c = jacobi.constants(m)
    z0 = jacobi.to_jacobi(m, rec["q0"], rec["v0"])
    th = float(rec.get("relative_rotation") or 0.0)
    t0 = time.time()
    zT, Phi, info = dp853.propagate(m, z0, float(rec["period"]), rtol=rtol, atol=atol)
    ok = all(math.isfinite(x) for x in zT) and all(math.isfinite(x) for row in Phi for x in row)
    if not ok:
        return {"kind": "dp", **info, "failed": "non-finite result", "seconds": time.time() - t0}
    a = reduce.analyse(c, z0, zT, Phi, math.cos(th), math.sin(th))
    out = {"kind": "dp", **info, **_pack(a)}
    out["phi_max_log2"] = math.log2(max(abs(x) for row in Phi for x in row))
    out["seconds"] = time.time() - t0
    return out


def run_mp(rec, p, tol, time_budget=None, exact=None):
    import mpmath
    ex = exact or jacobi.exact_state(rec)
    t0 = time.time()
    zT_i, Phi_i, info = taylor_fp.propagate(ex["m"], ex["z"], ex["T"], p=p, tol=tol, time_budget=time_budget)
    with mpmath.workprec(p + 16):
        mpf = mpmath.mpf
        fr = lambda x: mpf(x.numerator) / mpf(x.denominator)   # noqa: E731
        sc = mpf(2) ** (-p)
        m = [fr(x) for x in ex["m"]]
        c = jacobi.constants(m)
        z0 = [fr(x) for x in ex["z"]]
        zT = [mpf(x) * sc for x in zT_i]
        Phi = [[mpf(x) * sc for x in row] for row in Phi_i]
        th = fr(ex["theta"])
        a = reduce.analyse(c, z0, zT, Phi, mpmath.cos(th), mpmath.sin(th), sqrt=mpmath.sqrt, eps=2.0 ** (-p))
        out = {"kind": "mp", **info, **_pack(a, strfun=lambda x: mpmath.nstr(x, 40))}
    out["state_source"] = ex["state_source"]
    out["seconds"] = time.time() - t0
    return out


def judge(a, b):
    """Verdict of one rung from the looser run a and the tighter run b."""
    if "failed" in b or "failed" in a:
        return {"verdict": "undecided", "reason": "integration failed", "margin": None, "margin_err": None}
    spread = abs(a["margin"] - b["margin"])
    floor = b["roundoff_floor"]
    rsp = b["recip_margin_spread"]
    red = abs(b["margin"] - b["trace_sub_margin"])
    err = max(spread, floor, red, rsp if rsp is not None else math.inf)
    out = {"margin": b["margin"], "margin_err": err,
           "err_terms": {"tolerance_spread": spread, "recip_margin_spread": rsp, "roundoff_floor": floor,
                         "reduction_spread": red},
           "rho": b["rho"], "rho_spread": max(abs(a["rho"][i][k] - b["rho"][i][k]) for i in range(2) for k in range(2)),
           "closure_cart": b["closure_cart"], "active_term": b["active_term"]}
    if "margin_str" in b:
        out["margin_str"] = b["margin_str"]
        out["rho_str"] = b["rho_str"]
    if not (b["closure_cart"] <= CLOSURE_GATE):
        out.update(verdict="undecided", reason="orbit not followed (closure above gate)")
    elif b["margin"] > K_SIGMA * err:
        out.update(verdict="stable", reason="margin > k err")
    elif b["margin"] < -K_SIGMA * err:
        out.update(verdict="unstable", reason="margin < -k err")
    else:
        out.update(verdict="undecided", reason="|margin| within k err")
    return out


def label_record(rec, max_rung=1, mp_time_budget=None, keep_runs=True, force_rung=0):
    """Label one record.  Returns a JSON-able dict.

    max_rung          highest rung to try (0 = double precision only)
    mp_time_budget    seconds allowed for all multiprecision work on this record (None = no limit)
    force_rung        climb at least to this rung even if a lower rung already decided
    """
    t0 = time.time()
    out = {"id": rec["id"], "labeller": "B", "masses": [float(x) for x in rec["masses"]],
           "period": float(rec["period"]), "theta": float(rec.get("relative_rotation") or 0.0),
           "k_sigma": K_SIGMA, "closure_gate": CLOSURE_GATE}
    runs, rungs = [], []
    try:
        a = run_dp(rec, **DP_RUNS[0])
        b = run_dp(rec, **DP_RUNS[1])
        runs += [a, b]
        j = judge(a, b)
        j["rung"] = 0
        rungs.append(j)
    except Exception as e:  # noqa: BLE001
        out["error"] = f"dp: {type(e).__name__}: {e}"
        j = {"verdict": "undecided", "reason": out["error"], "margin": None, "margin_err": None, "rung": 0}
        rungs.append(j)
    rung = 0
    exact = None
    L = 0.0
    for r in runs:
        if "phi_max_log2" in r and math.isfinite(r["phi_max_log2"]):
            L = max(L, r["phi_max_log2"])
    while ((j["verdict"] == "undecided" and rung < max_rung) or rung < force_rung) and "dp: Value" not in out.get("error", ""):
        rung += 1
        left = None if mp_time_budget is None else mp_time_budget - (time.time() - t0)
        if left is not None and left <= 0:
            out["stopped"] = f"multiprecision time budget exhausted before rung {rung}"
            break
        try:
            exact = exact or jacobi.exact_state(rec)
            pair = []
            for cfg in MP_RUNGS[rung]:
                Lb = int(math.ceil(max(L, 0.0)))
                p = cfg["p"] + 2 * Lb
                p = (p + 31) // 32 * 32
                tol = cfg["tol"] * 2.0 ** (-Lb)
                left = None if mp_time_budget is None else mp_time_budget - (time.time() - t0)
                r_ = run_mp(rec, p, tol, time_budget=left, exact=exact)
                r_["rung"] = rung
                pair.append(r_)
                if r_["phi_max_log2"] > L + 8:
                    # the variational matrix is larger than assumed: redo this rung with the new size
                    L = float(r_["phi_max_log2"])
                    pair = None
                    break
            if pair is None:
                rung -= 1
                out["relaunch_for_phi_growth"] = out.get("relaunch_for_phi_growth", 0) + 1
                if out["relaunch_for_phi_growth"] > 4:
                    out["stopped"] = "variational matrix kept growing; gave up"
                    break
                continue
            L = max(L, float(pair[1]["phi_max_log2"]))
            runs += pair
            jn = judge(pair[0], pair[1])
            jn["rung"] = rung
            prev = j
            rungs.append(jn)
            j = jn
            if (j["verdict"] == "undecided" and prev.get("margin_err") is not None and j.get("margin_err") is not None
                    and j["closure_cart"] <= CLOSURE_GATE and j["margin_err"] > 0.1 * prev["margin_err"] and rung >= 2):
                out["stopped"] = "error estimate no longer improves with precision (limited by the catalogue state)"
                break
        except TimeoutError as e:
            out["stopped"] = str(e)
            break
        except Exception as e:  # noqa: BLE001
            out["error"] = f"mp rung {rung}: {type(e).__name__}: {e}"
            break
    out["verdict"] = j["verdict"]
    out["reason"] = j.get("reason")
    out["rung"] = j.get("rung", 0)
    for k in ("margin", "margin_err", "err_terms", "rho", "rho_spread", "closure_cart", "active_term", "margin_str", "rho_str"):
        if k in j:
            out[k] = j[k]
    out["rungs"] = [{k: v for k, v in jj.items() if k not in ("rho_str",)} for jj in rungs]
    if runs:
        last = runs[-1]
        for k in ("branch", "sympl4", "sympl8", "recip_c3", "recip_det", "dE_rel", "dL", "fix_time", "fix_rot",
                  "leak", "spectral_radius", "s1", "s2", "sD", "A", "B", "D", "xcheck_margin", "xcheck_branch",
                  "sin_angle_time_rotation", "homographic_residual", "M4_norm", "M8_norm", "trace_sub_margin",
                  "trace_sub_rho"):
            if k in last:
                out[k] = last[k]
        dp = [r for r in runs if r["kind"] == "dp" and "failed" not in r]
        if dp:
            out["dp_closure_cart"] = dp[-1]["closure_cart"]
            out["dp_margin"] = dp[-1]["margin"]
            out["dp_rho"] = dp[-1]["rho"]
    if keep_runs:
        out["runs"] = runs
    out["seconds"] = time.time() - t0
    return out
