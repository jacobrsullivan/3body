"""label_v2: the outcome label "regular and near" with a repaired "near" condition.

DEVELOPMENT work of experiment 100 (iteration round 3 of the campaign rf-influence-v1). Nothing
in this file is frozen until a protocol says so. Units: G = 1.

Definition (three sentences)
----------------------------
1. A neighbour is "regular" at a horizon of N periods when it reaches N periods without escape,
   close approach or step limit, its relative energy error is at most 1e-9 and its MEGNO is
   finite and at most 3.0 (the frozen label of rfi.neighbourhood.classify with the departure
   bound and the drift test switched off).
2. Its linear excursion L is the stored excursion measurement (largest distance of the sampled
   shape (r12, r13, r23) / ell from the reference shape curve) applied to the same initial
   displacement moved by the LINEARISED flow along the orbit, over the first P* periods, where
   P* = N if mu ** N <= G_GROWTH and otherwise the whole number of periods in which mu grows a
   displacement by the factor G_GROWTH (at least 1); mu is the largest modulus of the eigenvalues
   of the orbit's reduced monodromy matrix.
3. The neighbour is "near" when its stored excursion over the N periods is at most C_LINEAR times
   L, and "regular and near" when it is both.

What the label needs
--------------------
- the neighbour record written by rfi.neighbourhood.run_job (status, horizons[N].alive / megno /
  energy_err / excursion);
- the linear excursion of that neighbour. It does not depend on the outcome of the neighbour
  run: it is computed from the reference state of the orbit and the neighbour's initial state
  (`linear_excursion`, or `neighbour_linear` which draws the neighbour again with the frozen
  sampler). A pipeline should compute it when it runs the neighbour and store it in the record as
      record["linear"] = {"<N>": {"span": P*, "excursion": L}, ...}
  `label` also accepts it through context["linear"][record["id"]], and computes it on the fly when
  the context holds the orbit ("orb") and the seed of the draw ("base_seed").
- per orbit: mu (`orbit_context`).

The stability verdict of the orbit is not an input. mu is: it is a property of the linearised
flow, and it enters only through P*.

Functions that integrate (orbit_context, linear_excursion, neighbour_linear) import rfi lazily;
the labelling functions (span_periods, base_label, near, label, outcomes) need numpy only.
"""
from __future__ import annotations

import math

import numpy as np

#: thresholds of "regular" (frozen values of experiments/080_lockbox/config_lockbox.json)
MEGNO_MAX = 3.0
ENERGY_MAX = 1e-9
#: constants of "near" (recommended by experiment 100; development phase)
C_LINEAR = 3.0
G_GROWTH = 3.0
#: outcome levels (PROTOCOL.md section 2)
Y_RHO = 1e-4
Y_LEVEL = 0.9
Z_LEVEL = 0.5

LABELS = ("regular_near", "regular_not_near", "chaotic", "unreliable", "escape", "close", "steplimit", "fail")


# ------------------------------------------------------------------------------------------------
# Pure functions
# ------------------------------------------------------------------------------------------------

def span_periods(mu, horizon, g=G_GROWTH):
    """P*: the number of periods over which the linear excursion is taken.

    horizon (N) when mu ** N <= g, i.e. when the linearised flow grows no displacement by more
    than the factor g over the horizon (every linearly stable orbit, and orbits so weakly
    linearly unstable that the horizon does not show it); otherwise floor(ln g / ln mu), and at
    least 1. mu: largest modulus of the eigenvalues of the reduced monodromy matrix."""
    horizon = int(horizon)
    mu, g = float(mu), float(g)
    if not math.isfinite(mu) or mu <= 0.0:
        raise ValueError(f"mu must be a positive finite number, got {mu!r}")
    if g <= 1.0:
        raise ValueError("g must exceed 1")
    if horizon < 1:
        raise ValueError("horizon must be at least one period")
    if mu <= 1.0 or horizon * math.log(mu) <= math.log(g):
        return horizon
    return max(1, min(horizon, int(math.floor(math.log(g) / math.log(mu)))))


def base_label(record, horizon):
    """'regular', 'chaotic', 'unreliable', 'escape', 'close', 'steplimit' or 'fail': the frozen
    label of rfi.neighbourhood.classify with the departure bound off and the drift test off."""
    h = (record.get("horizons") or {}).get(str(int(horizon)))
    if record.get("status") == "error" or h is None:
        return "fail"
    if not h.get("alive"):
        return record["status"] if record.get("status") in ("escape", "close", "steplimit") else "fail"
    if h.get("energy_err", record.get("energy_err", 0.0)) > ENERGY_MAX:
        return "unreliable"
    megno = h["megno"]
    if megno > MEGNO_MAX or not math.isfinite(megno):
        return "chaotic"
    return "regular"


def _stored_linear(record, horizon, context):
    key = str(int(horizon))
    lin = record.get("linear")
    if lin and key in lin:
        return lin[key]
    table = (context or {}).get("linear")
    if table and record.get("id") in table and key in table[record["id"]]:
        return table[record["id"]][key]
    return None


def near(record, horizon, context=None, c=C_LINEAR, g=G_GROWTH):
    """True when the neighbour's excursion over `horizon` periods is at most c times its linear
    excursion over the first P* periods. Raises if the neighbour did not reach the horizon or if
    the linear excursion is neither stored nor computable from the context."""
    h = (record.get("horizons") or {}).get(str(int(horizon)))
    if not h or not h.get("alive"):
        raise ValueError("near() is defined only for a neighbour that reached the horizon")
    context = context or {}
    lin = _stored_linear(record, horizon, context)
    if lin is None:
        if "orb" not in context or "base_seed" not in context:
            raise KeyError("no linear excursion for this neighbour: store record['linear'], give "
                           "context['linear'], or give context['orb'] and context['base_seed']")
        mu = context["mu"] if "mu" in context else orbit_context(context["orb"])["mu"]
        lin = neighbour_linear(context["orb"], record, context["base_seed"], [horizon], mu, g)[str(int(horizon))]
    elif "mu" in context:
        want = span_periods(context["mu"], horizon, g)
        if int(lin["span"]) != want:
            raise ValueError(f"stored linear excursion has span {lin['span']}, the rule asks for {want}")
    return bool(h["excursion"] <= c * float(lin["excursion"]))


def label(record, horizon, context=None, c=C_LINEAR, g=G_GROWTH):
    """Label of one neighbour at a horizon (in periods): 'regular_near', 'regular_not_near',
    'chaotic', 'unreliable', 'escape', 'close', 'steplimit' or 'fail'.

    record: a neighbour record of rfi.neighbourhood.run_job. context (per orbit): {"mu": ...} and,
    unless the record holds record["linear"], either "linear": {neighbour id: {"<N>": {"span",
    "excursion"}}} or "orb" and "base_seed" (then the linear excursion is computed here)."""
    b = base_label(record, horizon)
    if b != "regular":
        return b
    return "regular_near" if near(record, horizon, context, c, g) else "regular_not_near"


def shares(labels_by_rung):
    """labels_by_rung: {rho: list of labels of every sampled neighbour of the rung}. Returns the
    list of (rho, share of 'regular_near'), in order of increasing rho. Every sampled neighbour
    counts in the denominator."""
    return [(float(rho), sum(1 for x in labs if x == "regular_near") / len(labs))
            for rho, labs in sorted(labels_by_rung.items()) if len(labs)]


def outcome_Y(labels_by_rung, y_rho=Y_RHO, level=Y_LEVEL):
    """Y of PROTOCOL.md section 2 with this label: 1 when the share of 'regular_near' neighbours
    at the rung y_rho is at least `level`."""
    for rho, s in shares(labels_by_rung):
        if abs(math.log(rho / y_rho)) < 1e-9:
            return int(s >= level)
    raise KeyError(f"no rung at rho = {y_rho}")


def outcome_Z(labels_by_rung, level=Z_LEVEL, connected=False):
    """Per-rung outcome: {rho: 1 when at least `level` of the rung's neighbours are
    'regular_near'}. connected=True also asks for the same at every smaller rung of the ladder
    (the rung lies inside the region that starts at the orbit; this is how rho_50 of
    rfi.neighbourhood.regular_radius reads the share curve)."""
    out, ok = {}, True
    for rho, s in shares(labels_by_rung):
        z = s >= level
        ok = ok and z
        out[rho] = int(ok if connected else z)
    return out


# ------------------------------------------------------------------------------------------------
# Functions that integrate (rfi imported lazily)
# ------------------------------------------------------------------------------------------------

def _strided_fractions(orb):
    """Times, in periods, of the samples that rfi.neighbourhood.run_state uses for the excursion."""
    s = int(orb["samples_per_period"])
    stride = max(1, s // 16)
    return np.arange(0, s, stride) / s


def _variational_grid(x, masses, times):
    """States and Jacobians of the flow from x at the given times (first time 0)."""
    from rfi import dynamics as dyn
    ta = dyn.integrator(2, 1, 0, 1e-18)
    ta.time = 0.0
    ta.pars[:] = masses
    ta.state[:12] = x
    ta.state[12:] = np.eye(12).ravel()
    arr = np.asarray(ta.propagate_grid(np.asarray(times, float))[-1])
    return arr[:, :12].copy(), arr[:, 12:].reshape(len(times), 12, 12).copy()


def reduced_monodromy(orb, xb=None):
    """(M_red, B, Phi-grid data) at the base point xb (default: the orbit's reference state).
    M_red = B^T G R(-theta) Phi(T) B: the monodromy matrix composed with the inverse of the
    orbit's relative rotation, in the frozen basis B of the reduced normal space (orthonormal in
    the scale-free norm with metric G)."""
    from rfi import dynamics as dyn
    from rfi import neighbourhood as nb
    if int(orb["dim"]) != 2:
        raise NotImplementedError("label_v2 is written for planar orbits")
    masses = np.asarray(orb["masses"], float)
    xb = np.asarray(orb["state0"], float) if xb is None else np.asarray(xb, float)
    frac = _strided_fractions(orb)
    X, Phi = _variational_grid(xb, masses, orb["period"] * np.concatenate([frac, [1.0]]))
    g = nb.metric_diagonal(masses, 2, orb["ell"], orb["u"])
    B = nb.normal_basis(xb, masses, 2, orb["ell"], orb["u"])
    theta = float(orb.get("relative_rotation") or 0.0)
    Mred = B.T @ (g[:, None] * (dyn.rotation_matrix(-theta, 2) @ Phi[-1] @ B))
    return Mred, B, g, X[:-1], Phi[:-1]


def orbit_context(orb):
    """Per-orbit context of the label: {"id", "mu", "normal_dim"}. mu is the largest modulus of
    the eigenvalues of the reduced monodromy matrix at the orbit's reference state. One
    integration of the variational equations over one period."""
    Mred, B, _, _, _ = reduced_monodromy(orb)
    return {"id": orb.get("id"), "mu": float(np.abs(np.linalg.eigvals(Mred)).max()), "normal_dim": int(B.shape[1])}


def linear_excursion(orb, x, phase, spans):
    """The stored excursion measurement applied to the linearised motion of one neighbour.

    orb: orbit dict of rfi.neighbourhood.prepare_orbit; x: initial state of the neighbour (12
    numbers, planar); phase: orbit phase of its base point, in [0, 1); spans: periods P.
    Returns {P: L_P}, L_P = largest distance from the reference shape polyline
    (rfi.neighbourhood.reference_shape_curve, shape_excursion) of the points
        x_ref(t0 + n T + j T / m) + Phi_j B c_n,    c_n = M_red^n c_0,   c_0 = B^T G (x - x_b),
    over n < P and the m strided sample times j / m of a period: the same curve, the same
    function and the same sample times as the stored "excursion" of the neighbour run."""
    from rfi import neighbourhood as nb
    spans = sorted(int(p) for p in spans)
    if not spans or spans[0] < 1:
        raise ValueError("spans must be whole numbers of periods, at least 1")
    xb = nb.base_point(orb, float(phase))
    Mred, B, g, X, Phi = reduced_monodromy(orb, xb)
    n_max, m = spans[-1], len(X)
    c = np.empty((n_max, B.shape[1]))
    c[0] = B.T @ (g * (np.asarray(x, float) - xb))
    with np.errstate(over="ignore", invalid="ignore"):
        for n in range(1, n_max):
            c[n] = Mred @ c[n - 1]
        c = np.nan_to_num(np.clip(c, -1e150, 1e150), nan=1e150)
        pts = X[None, :, :] + np.einsum("jab,nb->nja", Phi @ B, c)
        shape = nb.pair_distances(pts[..., :6].reshape(n_max, m, 3, 2)) / orb["ell"]
        shape = np.nan_to_num(shape, nan=1e150, posinf=1e150)
    exc = nb.shape_excursion(shape.reshape(-1, 3), nb.reference_shape_curve(orb)).reshape(n_max, m)
    run = np.maximum.accumulate(exc.max(axis=1))
    return {p: float(run[p - 1]) for p in spans}


def neighbour_linear(orb, record, base_seed, horizons, mu=None, g=G_GROWTH):
    """Linear excursions of a stored neighbour, in the form label() reads:
    {"<N>": {"span": P*, "excursion": L}} for N in horizons. The neighbour is drawn again with
    the frozen sampler from (orbit id, rho_index, k, base_seed); its phase must equal the stored
    one (the draw is reproducible only from the stored reference state of the orbit)."""
    from rfi import neighbourhood as nb
    mu = orbit_context(orb)["mu"] if mu is None else float(mu)
    x, info = nb.sample_neighbour(orb, record["rho"], record["rho_index"], record["k"], int(base_seed), "uniform")
    if "phase" in record and info["phase"] != record["phase"]:
        raise RuntimeError(f"neighbour {record.get('id')} is not reproduced: phase {info['phase']} != {record['phase']}")
    spans = {int(n): span_periods(mu, n, g) for n in horizons}
    lin = linear_excursion(orb, x, info["phase"], set(spans.values()))
    return {str(n): {"span": p, "excursion": lin[p]} for n, p in spans.items()}
