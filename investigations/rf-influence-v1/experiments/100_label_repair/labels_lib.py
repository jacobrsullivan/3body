"""DEVELOPMENT, exploratory. Candidate "near" conditions evaluated on the stored neighbour table.

A neighbour is "regular" at a horizon when it reached the horizon, its energy error is at most
1e-9 and its MEGNO is finite and at most 3.0 (the frozen label with the departure bound off,
rfi.neighbourhood.classify). A candidate adds a condition "near"; the label "regular and near" is
the conjunction. Shares count every sampled neighbour of the rung in the denominator.
"""
from __future__ import annotations

import numpy as np

import lr_lib as L


class Table:
    def __init__(self):
        self.orbits = L.load_orbits()
        self.n = L.load_neigh()
        n = self.n
        self.no = len(self.orbits)
        self.nr = int(n["rho_index"].max()) + 1
        self.orb = n["orbit"]
        self.ri = n["rho_index"]
        self.rho = n["rho"]
        self.cell = self.orb * self.nr + self.ri
        self.count = np.bincount(self.cell, minlength=self.no * self.nr).reshape(self.no, self.nr)
        self.set = np.array([o["set"] for o in self.orbits])
        self.verdict = np.array([o["verdict"] for o in self.orbits])
        self.stratum = np.array([o["stratum"] for o in self.orbits])
        self.margin = np.array([o["margin"] for o in self.orbits])
        self.ladder = [np.array(o["ladder"]) for o in self.orbits]
        # index of the rung rho = 1e-4 in each orbit's ladder
        self.jy = np.array([int(np.argmin(np.abs(np.log(lad / L.Y_RHO)))) for lad in self.ladder])
        self.lin = None

    # ---------------------------------------------------------------- base label
    def regular(self, h="f"):
        n = self.n
        m = n[f"megno_{h}"]
        return n[f"alive_{h}"] & (n[f"energy_err_{h}"] <= L.ENERGY_MAX) & np.isfinite(m) & (m <= L.MEGNO_MAX)

    def exc(self, h="f"):
        return self.n[f"excursion_{h}"]

    # ---------------------------------------------------------------- aggregation
    def share(self, mask):
        """(orbits, rungs) share of neighbours with mask; nan where a rung has no neighbour."""
        k = np.bincount(self.cell, weights=mask.astype(float), minlength=self.no * self.nr).reshape(self.no, self.nr)
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.where(self.count > 0, k / self.count, np.nan)

    def Y(self, mask):
        s = self.share(mask)
        return (s[np.arange(self.no), self.jy] >= L.Y_LEVEL).astype(int)

    def y_share(self, mask):
        return self.share(mask)[np.arange(self.no), self.jy]

    def Z(self, mask):
        """Per-rung outcome: 1 when at least half of the rung's neighbours have mask; -1 no rung."""
        s = self.share(mask)
        return np.where(np.isnan(s), -1, (s >= L.Z_LEVEL).astype(int))

    def cell_median(self, values, mask):
        """Median of values over the neighbours with mask, per (orbit, rung); nan if none."""
        out = np.full(self.no * self.nr, np.nan)
        idx = np.nonzero(mask & np.isfinite(values))[0]
        order = idx[np.argsort(self.cell[idx], kind="stable")]
        cells = self.cell[order]
        if len(order):
            cut = np.nonzero(np.diff(cells))[0] + 1
            for part in np.split(order, cut):
                out[self.cell[part[0]]] = np.median(values[part])
        return out.reshape(self.no, self.nr)

    def cell_count(self, mask):
        return np.bincount(self.cell, weights=mask.astype(float), minlength=self.no * self.nr).reshape(self.no, self.nr)

    # ---------------------------------------------------------------- candidates
    def near(self, variant, h="f", **kw):
        n = self.n
        e = n[f"excursion_{h}"]
        if variant == "a_off":
            return np.ones(len(e), bool)
        if variant.startswith("frozen"):
            bound = float(variant[len("frozen"):])
            with np.errstate(invalid="ignore"):
                return ~(e / np.maximum(n["exc_first"], 1e-300) > bound)
        if variant == "d_drift":
            with np.errstate(invalid="ignore"):
                return ~(n[f"drift_{h}"] > kw.get("drift", L.DRIFT_MAX))
        raise KeyError(variant)


# ------------------------------------------------------------------------------------------------
# Candidates that need more than one neighbour record
# ------------------------------------------------------------------------------------------------

def _attach_linear(T):
    if T.lin is None:
        d = np.load(L.OUT / "linear_all.npz")
        T.lin = {"pgrid": d["pgrid"], "gain": d["gain"], "fresh_q": d["fresh_q"],
                 "mu": d["lam_red"].max(axis=1)}
    return T.lin


def span_periods(mu, horizon, g):
    """P* of candidate (c): the horizon when the largest multiplier modulus mu grows a displacement
    by at most the factor g over the horizon (mu ** horizon <= g); otherwise the number of periods
    in which it grows it by g, ln g / ln mu, and at least one period."""
    lm = np.log(np.maximum(mu, 1.0))
    with np.errstate(divide="ignore", invalid="ignore"):
        p = np.where(lm * horizon <= np.log(g), horizon * 1.0, np.maximum(1.0, np.log(g) / lm))
    return np.minimum(p, horizon)


def near_linear(T, h="f", c=3.0, g=3.0, orbit_level=None):
    """Candidate (c). near <=> excursion <= c * rho * gain(P*), gain = first-order excursion per
    unit rho of the same initial displacement over the first P* periods (P* rounded down to the
    grid of d01_linear.py). orbit_level = index into the fresh-draw quantiles (0: median, 1: 90 %,
    2: 95 %, 3: 99 %, 4: largest of 256) replaces the neighbour's own gain by a number of the
    orbit (candidate (e))."""
    lin = _attach_linear(T)
    pg = lin["pgrid"]
    hz = np.array([o["n_final"] if h == "f" else o["n_mid"] for o in T.orbits], float)
    p = span_periods(lin["mu"], hz, g)
    j = np.searchsorted(pg, p + 1e-9, side="right") - 1
    j = np.maximum(j, 0)
    if orbit_level is None:
        gain = lin["gain"][np.arange(len(T.orb)), j[T.orb]]
    else:
        gain = lin["fresh_q"][np.arange(T.no), orbit_level, j][T.orb]
    with np.errstate(invalid="ignore"):
        return T.n[f"excursion_{h}"] <= c * T.rho * gain


def prop_reference(T, h="f", who="alive", n_min=1):
    """Candidate (b), per orbit: E0 (median excursion at the smallest distance), the log-slope of
    the median excursion between the two smallest distances, and rho_0. who: 'alive' (neighbours
    that reached the horizon) or 'regular'."""
    mask = T.n[f"alive_{h}"] if who == "alive" else T.regular(h)
    med = T.cell_median(T.n[f"excursion_{h}"], mask)
    cnt = T.cell_count(mask & np.isfinite(T.n[f"excursion_{h}"]))
    e0, e1 = med[:, 0].copy(), med[:, 1].copy()
    e0[cnt[:, 0] < n_min] = np.nan
    e1[cnt[:, 1] < n_min] = np.nan
    r0 = np.array([lad[0] for lad in T.ladder])
    r1 = np.array([lad[1] for lad in T.ladder])
    with np.errstate(invalid="ignore", divide="ignore"):
        slope = np.log(e1 / e0) / np.log(r1 / r0)
    return e0, slope, r0


def near_prop(T, h="f", c=10.0, slope_min=0.5, who="alive", n_min=1, ref=None):
    """Candidate (b). near <=> the orbit passes the gate (slope >= slope_min) and
    excursion <= c * (rho / rho_0) * E0. ref = (E0, slope, rho_0) overrides the reference (used
    for horizons at which the two smallest distances were not run)."""
    e0, slope, r0 = ref if ref is not None else prop_reference(T, h, who, n_min)
    with np.errstate(invalid="ignore"):
        gate = slope >= slope_min
        bound = c * (T.rho / r0[T.orb]) * e0[T.orb]
        return gate[T.orb] & (T.n[f"excursion_{h}"] <= bound)


def candidate(T, name, h="f", scale=1.0, **kw):
    """Named candidates with their central constants; scale multiplies the candidate's constant."""
    if name == "a":
        return T.near("a_off", h)
    if name == "frozen":
        return T.near(f"frozen{10.0 * scale:g}", h)
    if name == "b":
        return near_prop(T, h, c=10.0 * scale, **kw)
    if name == "b_reg":
        return near_prop(T, h, c=10.0 * scale, who="regular", **kw)
    if name == "c":
        return near_linear(T, h, c=3.0 * scale, **kw)
    if name == "e":
        return near_linear(T, h, c=3.0 * scale, orbit_level=4, **kw)
    if name == "d":
        return T.near("d_drift", h, drift=L.DRIFT_MAX * scale)
    raise KeyError(name)


# ------------------------------------------------------------------------------------------------
# Candidate (c) as it would be frozen: the stored measurement applied to the linearised motion,
# at the exact span P* (d01b_linear_obs.py, d01c_exact_spans.py)
# ------------------------------------------------------------------------------------------------

def _attach_obs(T):
    if getattr(T, "obs", None) is None:
        d = np.load(L.OUT / "linear_obs_all.npz")
        x = np.load(L.OUT / "linear_exact_main.npz")
        T.obs = {"pgrid": d["pgrid"], "L": d["L"], "glist": x["glist"], "x_nidx": x["nidx"], "x_L": x["L"],
                 "x_span": x["span"], "mu": np.load(L.OUT / "linear_all.npz")["lam_red"].max(axis=1)}
    return T.obs


def linear_obs(T, h="f", g=3.0):
    """Per neighbour: (L, span). L = the stored excursion measurement applied to the linearised
    motion over the first P* = span periods (label_v2.span_periods with the orbit's mu)."""
    import label_v2 as V2
    obs = _attach_obs(T)
    pg = obs["pgrid"]
    hz = np.array([o["n_final"] if h == "f" else o["n_mid"] for o in T.orbits])
    span_o = np.array([V2.span_periods(m, n, g) for m, n in zip(obs["mu"], hz)])
    jh = np.searchsorted(pg, hz)
    assert (pg[jh] == hz).all()
    Lh = obs["L"][np.arange(len(T.orb)), jh[T.orb]].copy()
    span = span_o[T.orb].copy()
    short = (span_o < hz)[T.orb]
    Lh[short] = np.nan
    ig = int(np.argmin(np.abs(obs["glist"] - g)))
    assert abs(obs["glist"][ig] - g) < 1e-9, "g is not in GLIST of d01c_exact_spans.py"
    ih = 1 if h == "f" else 0
    xi = obs["x_nidx"]
    use = short[xi]
    assert (obs["x_span"][use, ig, ih] == span[xi[use]]).all()
    Lh[xi[use]] = obs["x_L"][use, ig, ih]
    return Lh, span


def near_linear_obs(T, h="f", c=3.0, g=3.0):
    Lh, _ = linear_obs(T, h, g)
    with np.errstate(invalid="ignore"):
        return T.n[f"excursion_{h}"] <= c * Lh
