"""Experiment 117: the normal-form cap. DEVELOPMENT PHASE; nothing here is frozen (the protocol
freezes, not this file).

    rho_capped = min(R, C_N x N)

R     a candidate radius of results/106_refine_judge/frozen_candidates.md (rho_geo for the proposed
      rule), unchanged.
N     a distance, computed from the orbit alone, at which the cubic part of the normalising change
      of variables of the Birkhoff normal form is as large as its linear part. Four record-level
      forms and two orbit-level forms are defined below.
C_N   one tuned number per form (table C_N below): tuned on the 24 orbits of the tuning half of the
      Lagrange development set (experiments 113 and 115) so that the median of
      log10(measured rho_50 / min(rho_geo, C_N x N)) is 0 there (c05_scores.py).

STATUS OF THE FORMS (results/117_validity_cap/cap_study.md). No form is recommended as the primary
(RECOMMENDED is None). The record-level forms are not properties of the orbit: they change with the
starting phase of the record (N3 by a median factor 22 along a Lagrange development orbit) and
with the numbering of the bodies (by up to a factor 10). The orbit-level forms do not depend on
the numbering or the units, and they are set aside by the rule of LOGBOOK entry 16, decision
3(a): with their constants they lower the share of near pairs right on catalogue development sets
by more than 0.02 (pilot2: 0.115 for N3_worst, 0.213 for N3_typ). The one form of N3 that the
catalogue rule does not set aside is the stored one with C_N["N3"] = 5.12; it is a quantity of the
record.

1. The normalising change of variables (function normalising_map)
------------------------------------------------------------------
Input: the Taylor tensors P1, P2, P3 of the reduced return map of the orbit in section coordinates
s (4 numbers), P(s) = P1 s + P2 ss + P3 sss, symplectic for the constant form JS
(rfi.normal_form.reduced_map_jet).
 a. Eigen-coordinates. mu_j = exp(2 pi i omega_j), j = 1, 2, are the two multipliers of P1 with
    positive imaginary part, omega_1 <= omega_2; v_j their eigenvectors, scaled so that
    |Omega(Re v_j, Im v_j)| = 1/2 (Omega(a, b) = a^T JS b; its sign is the Krein sign sigma_j).
    s = 2 Re(v_1 z_1 + v_2 z_2); u = (z_1, conj z_1, z_2, conj z_2); lam = (mu_1, conj mu_1, mu_2,
    conj mu_2). The signed action of mode j is 2 pi sigma_j |z_j|^2. In these coordinates the map
    is u_c -> lam_c u_c + sum B[c,i,k] u_i u_k + sum C[c,i,j,k] u_i u_j u_k.
 b. Quadratic step. u = w + H2 ww with H2[c,i,k] = B[c,i,k] / (lam_i lam_k - lam_c). EVERY quadratic
    term is removed (40 monomials: 4 components x 10 index pairs). The divisor of a monomial has
    the modulus 2 |sin(pi k . omega)|, k its resonance vector (+e_m for each index z_m, -e_m for
    each conj z_m, minus the same for the component), of order |k_1| + |k_2| = 1 or 3.
 c. Cubic step. After step b the cubic coefficients of the map are R = C + 2 sym(B . H2). The 8
    monomials with k = (0, 0) (z_j |z_l|^2 in the component z_j, and their conjugates) are kept:
    they are the twist. The other 72 are removed by H3 = R / (lam_i lam_j lam_k - lam_c); their
    vectors k have order 2 (44 monomials) or 4 (28).
 d. Left out as resonant: only the 8 monomials whose vector k is exactly (0, 0). There is NO
    threshold on the divisor: a term whose divisor is small is removed like any other and its
    coefficient is then large. (The pipeline abstains when a line of order <= 4 is closer than
    1e-4 turns: twist status "near_resonance".)
 e. h2_max = the largest modulus of a monomial coefficient of H2 (multiplicity x |H2[c,i,k]|);
    h3_max = the same for the 72 monomials of H3. These are the numbers stored by
    rfi.normal_form.birkhoff under the same names (test_validity_cap.py).
 f. The coefficients depend on the section and on the coordinates on it (the chart); the twist
    does not. A record of K circuits has the coefficients of one circuit.

2. The record-level forms (functions N3, N2, N23, N3_cloud, N_from_record)
--------------------------------------------------------------------------
kappa_exact = phase average of (|c_1|^2 + |c_2|^2) / 4 (frozen_candidates.md section 1): the mean
of |z_1|^2 + |z_2|^2 of a displacement of unit distance rho.
    N3   = 1 / sqrt(h3_max kappa_exact)     largest cubic monomial coefficient x mean |z|^2 = 1
    N2   = 1 / (h2_max sqrt(kappa_exact))   largest quadratic coefficient x root mean |z|^2 = 1
    N23  = min(N2, N3) = sqrt(S3 U / (2 pi kappa_exact)): the campaign's score S3
           (S3_nf_radius = 2 pi min(1 / h2_max^2, 1 / h3_max) / U) with the conversion of rho_S2
    N3c  = the cloud form: for each ray of the fixed cloud of rho_geo (128 directions x every second
           of the 2,048 phases; a_j = |xi . c_j(phi)|) the level
               Lambda = max over the 72 cubic monomials of |coefficient| a_1^p1 a_2^p2 / sqrt(a_1^2 + a_2^2)
           (p_m = number of indices of the monomial that belong to mode m); N3c = lam^(-1/2), lam the
           level that rays of weight 1/2 reach or exceed (the rule of step 4 of rho_geo).
All four use the coefficients at ONE section in ONE chart: the starting state of the record, in
the chart of rfi.normal_form (positions relative to body 3, hyperplane orthogonal to the flow and
rotation directions in the Euclidean metric of those coordinates): the stored h2_max, h3_max.

3. The orbit-level forms (functions N3_orbit_from_sections, N3_orbit_of_record)
------------------------------------------------------------------------------
 a. Chart. At a point of the orbit the section is the reduced normal space of the neighbour draw
    (rfi.neighbourhood): displacements that keep energy and angular momentum to linear order and
    are orthogonal IN THE SCALE-FREE NORM to the flow and rotation directions; the level is restored
    along G^-1 grad H, G^-1 grad L. This is the chart in which the distance rho is defined. It does
    not depend on the numbering of the bodies or on the units (c_lib.make_norm_frame).
 b. Sections. P_SECTIONS = 16 phases equally spaced in the stretched time of experiment 101,
    starting at the record's starting state, with time weights w_g (c_lib.stretched_phases).
    h3_max(g), the twist and the stability angles are computed at each (tolerance 1e-18).
 c. Reliable sections. The twist and the angles do not depend on the section. A section is used
    when its twist equals the stored twist of the record to TAU_TOL = 1e-3 of its largest entry
    and its angles equal the stored ones to ANGLE_TOL = 1e-6 turns (reliable_sections).
 d. N3_worst = 1 / sqrt(largest h3_max(g) over the reliable sections x kappa_exact)
    N3_typ   = 1 / sqrt(h3_typ x kappa_exact), h3_typ the value that reliable sections of time
               weight 1/2 reach or exceed (the weighted-median rule of step 4 of rho_geo).
 e. N3x_worst, N3x_typ: the same with h3_max(g) replaced by the largest coefficient over the
    resonance vectors that are not on the nearest resonance line (function h3_off_nearest_line).
    This form was defined AFTER the scores of the six forms above had been seen (cap_study.md
    section 4); it is not one of the forms listed before the scores.

4. Ties and undefined cases (as experiments/115_lagrange_verify/capped_radius.py treats them)
---------------------------------------------------------------------------------------------
 - R equal to C_N x N: the common value; "the cap binds" means R > C_N x N (strictly).
 - R is NaN (the base radius abstains): NaN, abstain; counted with the base radius.
 - R is +infinity ("no limit found" of rho_geo): the result is C_N x N; counted and reported apart.
 - N undefined (returned as NaN; then rho_capped is NaN: abstain and count): h2_max or h3_max
   missing, non-finite or not positive (twist status other than "ok"; a divisor exactly 0);
   kappa_exact missing, non-finite or not positive; for the orbit-level forms also: a relative
   equilibrium (the record is marked rigid), a number of sections other than P_SECTIONS, or fewer
   than MIN_RELIABLE = 4 reliable sections. 0 of 362 development orbits for every form.
 - Fewer than APART_BELOW = 8 reliable sections: the value is returned and the orbit is counted
   and reported apart (5 of 362 development orbits, all in the opened family).
 - The maximum and the weighted level need no tie rule (a value, not an index, is returned).
 - C_N must be positive and finite (ValueError otherwise).
"""
from __future__ import annotations

import itertools
import math

import numpy as np

#: resonance vectors of the cubic terms (order 2 and 4), in a fixed order
K_CUB = ((2, 0), (0, 2), (1, 1), (1, -1), (4, 0), (0, 4), (3, 1), (3, -1), (1, 3), (1, -3), (2, 2), (2, -2))

#: tuned constants (median x = 0 on the tuning half; c03_scores.py, results/117_validity_cap/scores.json)
#: (c05_scores.py, results/117_validity_cap/scores.json, key "constants"), three significant digits
C_N = {"N3": 5.12, "N2": 52.8, "N23": 52.8, "N3c": 2.90, "N3_worst": 1.33, "N3_typ": 0.610,
       "N3x_worst": 1.33, "N3x_typ": 0.571}
#: no form is recommended as the primary (cap_study.md section 8). The one form that the catalogue
#: rule of LOGBOOK entry 16 does not set aside is the stored N3 with C_N["N3"]; it is a quantity
#: of the record.
RECOMMENDED = None
NOT_SET_ASIDE = ("N3", "N2", "N23", "N3c")
P_SECTIONS = 16
TAU_TOL = 1e-3                # a section is reliable when its twist equals the stored twist to this relative accuracy
ANGLE_TOL = 1e-6              # and its stability angles to this many turns
MIN_RELIABLE = 4              # fewer reliable sections: undefined
APART_BELOW = 8               # fewer reliable sections than this: the value is returned, the orbit is reported apart


# ------------------------------------------------------------------------------------------------
# 1. the normalising change of variables
# ------------------------------------------------------------------------------------------------
def _sym(t):
    k = t.ndim - 1
    out = np.zeros_like(t)
    for perm in itertools.permutations(range(1, k + 1)):
        out = out + t.transpose((0,) + perm)
    return out / math.factorial(k)


def _kvec(comp, idx):
    k = [0, 0]
    for i in idx:
        k[i // 2] += 1 if i % 2 == 0 else -1
    k[comp // 2] -= 1 if comp % 2 == 0 else -1
    return k


def _canon(k):
    if k[0] < 0 or (k[0] == 0 and k[1] < 0):
        return (-k[0], -k[1])
    return (k[0], k[1])


def normalising_map(P1, P2, P3, JS, mode_scale=(1.0, 1.0), mode_phase=(0.0, 0.0)):
    """Coefficients of the normalising change of variables u = w + H2 ww + H3 www of the map
    s -> P1 s + P2 ss + P3 sss (module text, section 1).

    mode_scale, mode_phase: for the normalisation check only; v_j is multiplied by
    mode_scale[j] exp(i mode_phase[j]) after the symplectic normalisation (the registered value is
    1 and 0).
    Returns a dict: omega, sigma, lam, V, H2 (4,4,4), H3 (4,4,4,4; zero at the resonant terms), R,
    tau (2,2), h2_max, h3_max and `terms`, one dict per monomial (degree, comp, idx, k, mult,
    coef = complex monomial coefficient of H2 or H3, h = |coef|, divisor, powers = (p1, p2))."""
    P1, P2, P3, JS = (np.asarray(a, dtype=float) for a in (P1, P2, P3, JS))
    ev, EV = np.linalg.eig(P1)
    up = [i for i in range(4) if ev[i].imag > 0]
    if len(up) != 2 or max(abs(abs(e) - 1.0) for e in ev) > 1e-6:
        raise ValueError("not elliptic")
    up.sort(key=lambda i: np.angle(ev[i]))
    vecs, sig, mus = [], [], []
    for n, i in enumerate(up):
        v = EV[:, i]
        om = float(v.real @ JS @ v.imag)
        if om == 0.0:
            raise ValueError("degenerate eigenvector")
        vecs.append(v / math.sqrt(2.0 * abs(om)) * float(mode_scale[n]) * np.exp(1j * float(mode_phase[n])))
        sig.append(1 if om > 0 else -1)
        mus.append(ev[i])
    V = np.column_stack([vecs[0], vecs[0].conj(), vecs[1], vecs[1].conj()])
    Vi = np.linalg.inv(V)
    lam = np.array([mus[0], np.conj(mus[0]), mus[1], np.conj(mus[1])])
    B = _sym(np.einsum("ca,aij,ik,jl->ckl", Vi, P2, V, V))
    C = _sym(np.einsum("ca,aijm,ik,jl,mn->ckln", Vi, P3, V, V, V))
    den2 = lam[None, :, None] * lam[None, None, :] - lam[:, None, None]
    H2 = B / den2
    R = C + 2.0 * _sym(np.einsum("jkb,kcd->jbcd", B, H2))
    den3 = lam[None, :, None, None] * lam[None, None, :, None] * lam[None, None, None, :] - lam[:, None, None, None]
    H3 = np.zeros_like(R)
    terms = []
    for comp in range(4):
        for idx in itertools.combinations_with_replacement(range(4), 2):
            mult = 1.0 if idx[0] == idx[1] else 2.0
            coef = mult * H2[(comp,) + idx]
            terms.append({"degree": 2, "comp": comp, "idx": idx, "k": _canon(_kvec(comp, idx)), "mult": mult, "coef": complex(coef),
                          "h": float(abs(coef)), "divisor": float(abs(den2[(comp,) + idx])),
                          "powers": (sum(1 for i in idx if i < 2), sum(1 for i in idx if i >= 2))})
        for idx in itertools.combinations_with_replacement(range(4), 3):
            kv = _kvec(comp, idx)
            if kv == [0, 0]:
                continue
            perms = set(itertools.permutations(idx))
            dv = den3[(comp,) + idx]
            val = R[(comp,) + idx] / dv if dv != 0 else complex(math.inf)
            for p in perms:
                H3[(comp,) + p] = val
            coef = len(perms) * val
            terms.append({"degree": 3, "comp": comp, "idx": idx, "k": _canon(kv), "mult": float(len(perms)), "coef": complex(coef),
                          "h": float(abs(coef)), "divisor": float(abs(dv)),
                          "powers": (sum(1 for i in idx if i < 2), sum(1 for i in idx if i >= 2))})
    d = np.zeros((2, 2), dtype=complex)
    for j in range(2):
        for l in range(2):
            d[j, l] = (3.0 if l == j else 6.0) * R[2 * j, 2 * j, 2 * l, 2 * l + 1] / lam[2 * j]
    tau = np.array([[sig[l] * d[j, l].imag / (4 * math.pi ** 2) for l in range(2)] for j in range(2)])
    return {"omega": [float(np.angle(m) / (2 * math.pi)) for m in mus], "sigma": sig, "lam": lam, "V": V, "H2": H2, "H3": H3, "R": R,
            "tau": 0.5 * (tau + tau.T), "tau_asym": float(abs(tau[0, 1] - tau[1, 0])), "re_d_max": float(np.abs(d.real).max()),
            "h2_max": max(t["h"] for t in terms if t["degree"] == 2), "h3_max": max(t["h"] for t in terms if t["degree"] == 3),
            "terms": terms}


# ------------------------------------------------------------------------------------------------
# 2. record-level forms
# ------------------------------------------------------------------------------------------------
def _pos(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return math.nan
    return x if (math.isfinite(x) and x > 0.0) else math.nan


def N3(h3_max, kappa_exact):
    """1 / sqrt(h3_max kappa_exact); NaN in the undefined cases of the module text."""
    h, k = _pos(h3_max), _pos(kappa_exact)
    return math.nan if (math.isnan(h) or math.isnan(k)) else 1.0 / math.sqrt(h * k)


def N2(h2_max, kappa_exact):
    """1 / (h2_max sqrt(kappa_exact)); NaN in the undefined cases."""
    h, k = _pos(h2_max), _pos(kappa_exact)
    return math.nan if (math.isnan(h) or math.isnan(k)) else 1.0 / (h * math.sqrt(k))


def N23(h2_max, h3_max, kappa_exact):
    """min(N2, N3) = sqrt(S3 U / (2 pi kappa_exact)); NaN if either is undefined."""
    a, b = N2(h2_max, kappa_exact), N3(h3_max, kappa_exact)
    return math.nan if (math.isnan(a) or math.isnan(b)) else min(a, b)


def N23_from_S3(S3, U, kappa_exact):
    """The same from the stored score S3 (scale-free action) and U = T |H|."""
    s, u, k = _pos(S3), _pos(U), _pos(kappa_exact)
    return math.nan if any(math.isnan(v) for v in (s, u, k)) else math.sqrt(s * u / (2.0 * math.pi * k))


def cubic_power_table(terms):
    """The largest |coefficient| of the cubic monomials of H3 for each split (p1, p2) of the degree
    between the two modes: array (g_30, g_21, g_12, g_03)."""
    g = np.zeros(4)
    for t in terms:
        if t["degree"] == 3:
            g[t["powers"][1]] = max(g[t["powers"][1]], t["h"])
    return g


def cubic_levels(g, a):
    """Lambda of every ray: a (rays, 2) = linear-order mode amplitudes per unit distance; g the table
    of cubic_power_table. A ray with a = (0, 0) gets 0."""
    a = np.asarray(a, float)
    a1, a2 = a[:, 0], a[:, 1]
    num = np.max(np.stack([g[0] * a1 ** 3, g[1] * a1 ** 2 * a2, g[2] * a1 * a2 ** 2, g[3] * a2 ** 3]), axis=0)
    nrm = np.sqrt(a1 ** 2 + a2 ** 2)
    return np.where(nrm > 0, num / np.where(nrm > 0, nrm, 1.0), 0.0)


def geo_cloud(c, w):
    """The fixed cloud of rays of rho_geo (frozen_candidates.md section 2, step 2): amplitudes
    a (rays, 2) = |xi . c_j(phi)| and normalised ray weights."""
    xi = np.random.default_rng([20261228, 1]).standard_normal((128, 4))
    xi /= np.linalg.norm(xi, axis=1)[:, None]
    cc, ww = np.asarray(c)[::2], np.asarray(w, float)[::2]
    proj = np.abs(np.einsum("gjk,dk->gdj", cc, xi)).reshape(-1, 2)
    wt = np.repeat(ww, 128)
    return proj, wt / wt.sum()


def level_at_half_weight(values, wt):
    """The value that rays (or sections) of weight 1/2 reach or exceed: values sorted in decreasing
    order (stable sort), earliest position at which the cumulated weight reaches 1/2 x (1 - 1e-12)."""
    v = np.asarray(values, float)
    o = np.argsort(-v, kind="mergesort")
    cw = np.cumsum(np.asarray(wt, float)[o])
    i = int(np.searchsorted(cw, 0.5 * cw[-1] * (1.0 - 1e-12), side="left"))
    return float(v[o][min(i, len(o) - 1)])


def N3_cloud(terms, c, w):
    """The cloud form N3c (module text, section 2); NaN when the level is not positive and finite."""
    g = cubic_power_table(terms)
    if not np.all(np.isfinite(g)):
        return math.nan
    a, wt = geo_cloud(c, w)
    lam = level_at_half_weight(cubic_levels(g, a), wt)
    return 1.0 / math.sqrt(lam) if (math.isfinite(lam) and lam > 0.0) else math.nan


# ------------------------------------------------------------------------------------------------
# 3. orbit-level forms
# ------------------------------------------------------------------------------------------------
def reliable_sections(tau_by_section, tau_ref, omega_by_section=None, omega_ref=None):
    """Which sections can be used. The twist matrix and the stability angles do not depend on the
    section, so a section at which the computed twist differs from the reference twist (the stored
    twist of the record) by more than TAU_TOL x its largest entry, or a computed angle by more
    than ANGLE_TOL turns, was computed badly (in double precision this happens at sections close
    to a close approach of two bodies) and is left out. Returns a boolean array."""
    tau = np.asarray(tau_by_section, float).reshape(-1, 2, 2)
    ref = np.asarray(tau_ref, float).reshape(2, 2)
    scale = float(np.abs(ref).max())
    if not (np.all(np.isfinite(ref)) and scale > 0):
        return np.zeros(len(tau), bool)
    with np.errstate(invalid="ignore"):
        ok = np.abs(tau - ref).max(axis=(1, 2)) <= TAU_TOL * scale
        if omega_by_section is not None and omega_ref is not None:
            om = np.asarray(omega_by_section, float).reshape(len(tau), 2)
            ok &= np.abs(om - np.asarray(omega_ref, float).reshape(1, 2)).max(axis=1) <= ANGLE_TOL
    return ok


def N3_orbit_from_sections(h3_by_section, weights, kappa_exact, tau_by_section, tau_ref, omega_by_section=None, omega_ref=None,
                           n_sections=P_SECTIONS):
    """(N3_worst, N3_typ, info) from h3_max at the sections of the orbit (chart of the neighbour
    draw), their time weights, kappa_exact, and the twist computed at each section with the
    reference twist. Only the reliable sections (reliable_sections) are used, with their weights.
    info: {"reliable": count, "report_apart": True when fewer than APART_BELOW sections are
    reliable, "reason": text when the result is NaN}. NaN, NaN in the undefined cases of the
    module text."""
    info = {"reliable": 0, "report_apart": False, "reason": ""}
    try:
        h = np.asarray(h3_by_section, float).ravel()
        w = np.asarray(weights, float).ravel()
    except (TypeError, ValueError):
        info["reason"] = "h3_max or the weights are not numbers"
        return math.nan, math.nan, info
    k = _pos(kappa_exact)
    if len(h) != int(n_sections) or len(w) != len(h):
        info["reason"] = "not %d sections" % int(n_sections)
        return math.nan, math.nan, info
    if math.isnan(k):
        info["reason"] = "kappa_exact is not a positive finite number"
        return math.nan, math.nan, info
    ok = reliable_sections(tau_by_section, tau_ref, omega_by_section, omega_ref)
    ok = ok & np.isfinite(h) & (h > 0) & np.isfinite(w) & (w > 0)
    info["reliable"] = int(ok.sum())
    if info["reliable"] < MIN_RELIABLE:
        info["reason"] = "fewer than %d reliable sections" % MIN_RELIABLE
        return math.nan, math.nan, info
    info["report_apart"] = info["reliable"] < APART_BELOW
    return 1.0 / math.sqrt(float(h[ok].max()) * k), 1.0 / math.sqrt(level_at_half_weight(h[ok], w[ok]) * k), info


def h3_off_nearest_line(cub_h, omega, K=1, m=(0, 0)):
    """h3_max with the nearest resonance line left out (a form added AFTER the scores of the other
    forms were seen; cap_study.md section 8).

    cub_h   the largest |coefficient| of the cubic part of the change of variables for each of the
            12 resonance vectors K_CUB, at one section
    omega   the two stability angles of the record; K, m: the record is K circuits of a shorter
            orbit with omega_j = K omega'_j - m_j (K = 1, m = (0, 0) for a single circuit)
    For each vector k: phi = (k . omega + k . m) / K (= k . omega' of one circuit), divisor
    2 |sin(pi phi)|, n = whole number nearest to phi (numpy.round), line = (k1, k2, n) divided by
    the greatest common divisor of the three, as rho_geo counts lines. The nearest line is the line
    of the vector with the smallest divisor (a tie goes to the earlier vector of K_CUB). Every
    vector on that line is left out; the result is the largest cub_h of the others.
    Returns (h3x, info) with info = {"nearest_vector", "divisor", "left_out"}."""
    h = np.asarray(cub_h, float).ravel()
    if len(h) != len(K_CUB):
        raise ValueError("cub_h must have one entry per vector of K_CUB")
    om = [float(omega[0]), float(omega[1])]
    K = int(K)
    lines, div = [], []
    for k in K_CUB:
        phi = (k[0] * om[0] + k[1] * om[1] + k[0] * int(m[0]) + k[1] * int(m[1])) / K
        n = int(np.round(phi))
        g = math.gcd(math.gcd(abs(k[0]), abs(k[1])), abs(n))
        lines.append((k[0] // g, k[1] // g, n // g))
        div.append(2.0 * abs(math.sin(math.pi * phi)))
    j = int(np.argmin(div))
    keep = np.array([ln != lines[j] for ln in lines])
    return float(h[keep].max()), {"nearest_vector": K_CUB[j], "divisor": float(div[j]), "left_out": [K_CUB[i] for i in range(len(K_CUB)) if not keep[i]]}


def N_from_record(twist, kappa_exact):
    """The record-level forms from the stored twist fields of a record (h2_max, h3_max of
    rfi.normal_form.analyse, as stored in prep.jsonl) and the stored kappa_exact:
    {"N3": ..., "N2": ..., "N23": ...}; NaN where undefined (twist status other than "ok")."""
    tw = twist or {}
    ok = tw.get("status", "ok") == "ok"
    h2, h3 = (tw.get("h2_max"), tw.get("h3_max")) if ok else (None, None)
    return {"N3": N3(h3, kappa_exact), "N2": N2(h2, kappa_exact), "N23": N23(h2, h3, kappa_exact)}


def N3_orbit_of_record(work, orb, twist, kappa_exact, tol=1e-18):
    """The orbit-level forms of one record: (N3_worst, N3_typ, info).

    work   the reference state the stored twist was computed from (field `work` of a prep.jsonl
           row: q0, v0, masses, period, relative_rotation)
    orb    the prepared orbit (field `orb`: state0, masses, period, ell, u, ...)
    twist  the stored twist fields (tau, omega; status "ok")
    Computes P_SECTIONS normal forms in the chart of the neighbour draw (c_lib.jets_at); a section
    whose computation fails is treated as not reliable. No neighbour is run."""
    import c_lib as CL
    info = {"reliable": 0, "report_apart": False, "reason": ""}
    if (twist or {}).get("status", "ok") != "ok" or twist.get("tau") is None:
        info["reason"] = "twist status is not ok"
        return math.nan, math.nan, info
    if orb.get("rigid"):
        info["reason"] = "relative equilibrium"
        return math.nan, math.nan, info
    tf, wsec = CL.stretched_phases(orb, P_SECTIONS)
    h3 = np.full(P_SECTIONS, math.nan)
    tau = np.full((P_SECTIONS, 2, 2), math.nan)
    om = np.full((P_SECTIONS, 2), math.nan)
    for g in range(P_SECTIONS):
        try:
            j = CL.jets_at(work, orb, shift=float(tf[g]), tol=tol, charts=("norm",))["norm"]
            co = normalising_map(j["P1"], j["P2"], j["P3"], j["JS"])
        except Exception:  # noqa: BLE001  (failed integration, not elliptic at this precision, ...)
            continue
        h3[g], tau[g], om[g] = co["h3_max"], co["tau"], co["omega"]
    return N3_orbit_from_sections(h3, wsec, kappa_exact, tau, twist["tau"], om, twist["omega"])


# ------------------------------------------------------------------------------------------------
# 4. the cap
# ------------------------------------------------------------------------------------------------
def rho_capped(radius, n, c_n):
    """min(radius, c_n x n) with the undefined cases of the module text."""
    c_n = float(c_n)
    if not (math.isfinite(c_n) and c_n > 0.0):
        raise ValueError("c_n must be a positive finite number")
    if radius is None or n is None:
        return math.nan
    radius, n = float(radius), float(n)
    if math.isnan(radius) or radius < 0.0:
        return math.nan
    if not math.isfinite(n) or n <= 0.0:
        return math.nan
    return min(radius, c_n * n)


def cap_binds(radius, n, c_n):
    """True when the cap gives the radius (strictly smaller than the base radius)."""
    r = rho_capped(radius, n, c_n)
    return bool(not math.isnan(r) and r < float(radius))


def predict_regular(rho, radius, n, c_n, linearly_stable=True, in_scope=True):
    """The yes/no rule: True ('regular at distance rho over the horizon'), False, or None (abstain).
    A linearly unstable orbit gets False. A tie rho == rho_capped counts as True."""
    if not in_scope:
        return None
    if not linearly_stable:
        return False
    r = rho_capped(radius, n, c_n)
    if math.isnan(r):
        return None
    return bool(float(rho) <= r)
