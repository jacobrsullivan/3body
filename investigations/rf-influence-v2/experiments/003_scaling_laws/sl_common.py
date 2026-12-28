"""Shared loading, derived quantities and scoring for experiment 003 (classical scalings).

DEVELOPMENT DATA of campaign 1. Nothing here is a test result.
"""
import math, os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(V2, "results", "003_scaling_laws")
TAB = os.path.join(V2, "data", "dev_table")

GROUPS8 = ["G01_opened", "G02_case1", "G03_case2", "G05_lagrange", "G06_hier_retro", "G07_hier_pro",
           "G08_quasi_satellite", "G09_resonant"]
HEAVY_LIGHT = ["G05_lagrange", "G08_quasi_satellite", "G09_resonant"]      # one heavy, two light (heavy share >= 0.91)
HIER = ["G02_case1", "G06_hier_retro", "G07_hier_pro", "G09_resonant"]     # the supergroup S5 of the table
SHORT = {"G01_opened": "opened", "G02_case1": "case1", "G03_case2": "case2", "G05_lagrange": "Lagrange",
         "G06_hier_retro": "hier. retro", "G07_hier_pro": "hier. pro", "G08_quasi_satellite": "quasi-sat. (N2)",
         "G09_resonant": "resonant (N3)"}
FEATURES = ["dmin_rmax", "dmin_ell", "rmax_ell", "Tstar", "hier", "hill_in", "dLL_RH", "e_in", "conv_min", "inv_Eperp"]
FEATURE_WORDS = {
    "dmin_rmax": "smallest pair distance / largest pair distance (table: d_min / r_max)",
    "dmin_ell": "smallest pair distance / orbit scale ell (table: d_min / ell)",
    "rmax_ell": "largest pair distance / ell (table: r_max / ell)",
    "Tstar": "scale-free period T |E|^1.5 / M^2.5 (table: Tstar)",
    "hier": "closest-pair split: smallest distance of the third body from the pair's centre of mass / largest separation of the pair (rout_min / rin_max)",
    "hill_in": "largest separation of the closest pair / its Hill radius, rout_min x (m_pair / (3 m_third))^(1/3)",
    "dLL_RH": "smallest distance between the two lighter bodies / their mutual Hill radius about the heaviest body",
    "e_in": "time mean of the osculating eccentricity of the closest pair",
    "conv_min": "ell x sqrt(M / m_min) / d_min: factor from rho to a displacement of the lightest body in units of d_min",
    "inv_Eperp": "1 / E_perp of campaign 1's round-4 library (the quantity of its cap)",
}


def load():
    d = pd.read_csv(os.path.join(TAB, "dev_orbits.csv"), low_memory=False)
    f = pd.read_csv(os.path.join(OUT, "orbit_features.csv"))
    s = d.merge(f, on="uid", how="left")
    M = s.m_total.values
    ms = np.sort(s[["m1", "m2", "m3"]].values, axis=1)
    ml, mm, mh = ms[:, 0], ms[:, 1], ms[:, 2]
    new = {}
    new["m_l"], new["m_m"], new["m_h"] = ml, mm, mh
    new["mu_L"] = (mm + ml) / M                    # the two lighter bodies / total
    new["mu_min"] = ml / M
    new["mu_mid"] = mm / M
    new["q_lm"] = ml / mm
    new["f_light"] = ml / (mm + ml)                # share of the lightest body in the light pair
    new["beta27"] = (ml * mm + ml * mh + mm * mh) / M ** 2
    new["y"] = np.log10(s.rho50.values)
    new["dmin_rmax"] = (s.d_min / s.r_max).values
    new["dmin_ell"] = (s.d_min / s.ell).values
    new["rmax_ell"] = (s.r_max / s.ell).values
    abar = 0.5 * (s.a_hm + s.a_hl).values
    new["R_Hmut"] = abar * ((mm + ml) / (3 * mh)) ** (1 / 3)
    new["dLL_RH"] = s.r_ml_min.values / new["R_Hmut"]
    new["hill_in"] = (s.rin_max / (s.rout_min * (s.m_inner_pair / (3 * s.m_outer)) ** (1 / 3))).values
    new["hier"] = (s.rout_min / s.rin_max).values
    new["conv_min"] = (s.ell * np.sqrt(M / ml) / s.d_min).values
    new["inv_Eperp"] = (1.0 / s.E_perp).values
    # hierarchical criterion of the Mardling-Aarseth kind, AS REMEMBERED (not checked against a source):
    # outer pericentre / inner semi-major axis >= 2.8 [(1 + q_out) (1 + e_out) / sqrt(1 - e_out)]^(2/5), q_out = m_third / m_pair
    qo = (s.m_outer / s.m_inner_pair).values
    eo = np.clip(s.e_out.values, 0, 0.99)
    new["Y_peri"] = (s.a_out * (1 - eo) / s.a_in).values
    new["Y_crit_MA"] = 2.8 * ((1 + qo) * (1 + eo) / np.sqrt(1 - eo)) ** 0.4
    new["X_here"] = ((s.a_out / s.a_in) ** 1.5 * np.sqrt(s.m_inner_pair / M)).values   # Kepler period ratio from mean elements
    s = pd.concat([s, pd.DataFrame(new, index=s.index)], axis=1)
    return s


def scoring_sample(s):
    """In-scope orbits measured over 2,000 periods that have a predicted radius of campaign 1's rule."""
    ok = s.role.isin(["in_scope", "hierarchical_in_scope"]) & (s.n_periods == 2000) & s.P_R.notna() & s.family_group.isin(GROUPS8)
    return s[ok].copy()


def load_curves(uids):
    c = pd.read_csv(os.path.join(TAB, "dev_share_curves.csv"), low_memory=False)
    c = c[(c.measurement == "main") & (c.horizon == 2000) & c.uid.isin(set(uids))]
    return c[["uid", "rho", "n", "n_regular"]].copy()


def near_pairs(curves, rho50):
    """(orbit, rung) pairs with abs(log10(rung / rho_50)) <= 0.5 (+1e-12), as PROTOCOL_ROUND4 section 2.
    rho50: Series uid -> coded rho_50. Returns a frame with uid, rho, good (share >= 1/2)."""
    c = curves.merge(rho50.rename("rho50"), left_on="uid", right_index=True)
    c = c[np.abs(np.log10(c.rho / c.rho50)) <= 0.5 + 1e-12].copy()
    c["good"] = 2 * c.n_regular >= c.n
    return c


def right_count(np_frame, pred):
    """pred: Series uid -> predicted radius. A rule is right on a near pair when 'rung <= radius' and
    'share >= 1/2' are both true or both false. Returns (right, pairs)."""
    p = np_frame.uid.map(pred).values
    ok = np.isfinite(p)
    r = ((np_frame.rho.values <= p) == np_frame.good.values) & ok
    return int(r.sum()), int(len(np_frame))


def best_single_radius(np_frame, rungs):
    """C0 of PROTOCOL_ROUND4 8.3: cuts r_1 / 2, geometric means of consecutive rungs, 2 r_n; most near pairs
    right, the smallest such cut on a tie."""
    rungs = sorted(set(float(r) for r in rungs))
    cuts = [rungs[0] / 2] + [math.sqrt(a * b) for a, b in zip(rungs[:-1], rungs[1:])] + [2 * rungs[-1]]
    best = (-1, None)
    for cut in cuts:
        r = int(((np_frame.rho.values <= cut) == np_frame.good.values).sum())
        if r > best[0]:
            best = (r, cut)
    return best[1], best[0]


def wls(X, y, w):
    sw = np.sqrt(w)
    b, *_ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
    return b


def percentile_r4(v, q):
    """Percentile by linear interpolation in the order of operations of campaign 1 (PROTOCOL_ROUND4 8.1)."""
    v = np.sort(np.asarray(v, float)); n = len(v)
    if n == 0:
        return float("nan")
    pos = (q / 100) * (n - 1); lo = int(math.floor(pos)); hi = int(math.ceil(pos))
    if lo == hi or v[lo] == v[hi]:
        return float(v[lo])
    return float(v[lo] + (pos - lo) * (v[hi] - v[lo]))
