"""Experiment 115: adversarial check of the Lagrange diagnosis (experiment 113). Shared helpers.

DEVELOPMENT PHASE, exploratory. Nothing here is frozen and nothing here is a test result.

What this module touches
------------------------
- Stored files of the Lagrange development set (results/113_lagrange_dev) and of the Lagrange
  pilot (results/111_lagrange_rehearsal): read-only.
- The master table of experiment 104, the predictions of experiment 106 and the stored
  preparation rows (prep.jsonl) of the five catalogue development sets: read-only.
- It never sets RFI_UNSEAL_LOCKBOX (and refuses to run if it is set), opens no file under
  data/*/sealed/, loads no catalogue and never calls lagrange_family.test_list().
- The candidate files of the coming test (results/102_round3_sets/A_candidates.json,
  D_candidates.json and every *candidates*.json of results/110_round3_test/sets/) are searched as text for
  id strings only, to assert that no orbit computed on here is listed. No id is printed.
- Code of other experiments is imported read-only with bytecode writing switched off:
  src/rfi (dynamics, neighbourhood), experiments/106_refine_judge/candidates.py (the candidate
  radii as written by the judge), experiments/111_lagrange_rehearsal/lagrange_family.py
  (parameters of the pilot list and, for a guard only, parameter triples of the test list).

Everything else (linear frame, E_lin, labels, radii, scoring) is written here from the written
definitions, not copied from experiment 113.
"""
from __future__ import annotations

import os
import sys

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
sys.dont_write_bytecode = True
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_k] = "1"
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. Experiment 115 is development work and never unseals.")

import json  # noqa: E402
import math  # noqa: E402
import pathlib  # noqa: E402
import re  # noqa: E402

import numpy as np  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "results" / "115_lagrange_verify"
R113 = ROOT / "results" / "113_lagrange_dev"
R111 = ROOT / "results" / "111_lagrange_rehearsal"
R104 = ROOT / "results" / "104_dev_master"
R106 = ROOT / "results" / "106_refine_judge"
for _p in (ROOT / "src", ROOT / "experiments" / "106_refine_judge", ROOT / "experiments" / "111_lagrange_rehearsal", HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

BANNER = ("DEVELOPMENT PHASE (experiment 115, adversarial check of the Lagrange diagnosis); exploratory; "
          "nothing here is a test result and nothing is frozen.")
MAX_WORKERS = 3
HORIZON, MID = 2000, 1000
SEED = 20270101                      # seed of every random step of this experiment

#: label v2 (experiments/100_label_repair/README.md section 6), written again here
MEGNO_MAX, ENERGY_MAX, C_LINEAR = 3.0, 1e-9, 3.0

CATALOGUE_SETS = {
    "opened": ROOT / "results/080_lockbox/liliao_large__nonhier135445",
    "R4": ROOT / "results/090_replication/R4",
    "pilot2": ROOT / "results/070_regular_pilot/liliao_large__roadmap_case2",
    "R3": ROOT / "results/090_replication/R3",
    "R2b": ROOT / "results/090_replication/R2b",
}
SET_ORDER = ("opened", "R4", "pilot2", "R3", "R2b")
RESERVED_FILES = ([ROOT / "results/102_round3_sets/A_candidates.json", ROOT / "results/102_round3_sets/D_candidates.json"]
                  + sorted((ROOT / "results/110_round3_test/sets").glob("*candidates*.json")))
#: (the *_exclusions*.json files of that folder list orbits that are ALREADY measured, the development
#: orbits among them, so that the test leaves them out; they are not lists of test orbits)


def workers(n):
    n = int(n)
    if not 1 <= n <= MAX_WORKERS:
        raise SystemExit(f"REFUSED: {n} workers; this experiment runs with 1 to {MAX_WORKERS} worker processes")
    return n


def read_jsonl(path):
    out = []
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def _default(o):
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, np.bool_):
        return bool(o)
    return str(o)


def write_json(path, obj):
    pathlib.Path(path).write_text(json.dumps(obj, indent=1, default=_default) + "\n")


# ------------------------------------------------------------------------------------------------
# guards
# ------------------------------------------------------------------------------------------------
def reserved_id_strings():
    """Every quoted string of the reserved candidate files that looks like a catalogue record id.
    The files are searched as text; nothing else of them is parsed, used or printed."""
    ids = set()
    for p in RESERVED_FILES:
        ids |= set(re.findall(r'"((?:liliao_large|hristov)[:\-][A-Za-z0-9_:\-]*[0-9._]+)"', p.read_text()))
    return ids


def assert_not_reserved(ids):
    hit = set(ids) & reserved_id_strings()
    if hit:
        raise RuntimeError(f"REFUSED: {len(hit)} orbits of this computation are listed as reserved test orbits")


def assert_lagrange_allowed(rid, params):
    """A Lagrange orbit may be used only if its id is a development draw of experiment 113 or a
    pilot orbit of experiment 111 and its parameters (beta, q, e) are those of no test candidate.
    Only the parameter triples of the test list are read (lagrange_family.test_params)."""
    import lagrange_family as lf
    if not (str(rid).startswith("lag113-D") or re.fullmatch(r"lag111-P[0-7]", str(rid))):
        raise RuntimeError("REFUSED: not a development or pilot orbit of the Lagrange family")
    t = lf.test_params()
    if (np.abs(t - np.asarray(params, dtype=float)[None, :]).max(axis=1) == 0.0).any():
        raise RuntimeError("REFUSED: the parameters of a test candidate")


# ------------------------------------------------------------------------------------------------
# label v2 and the measured radius, from stored neighbour records
# ------------------------------------------------------------------------------------------------
def label_v2(rec, horizon, near_on=True, c_lin=C_LINEAR):
    """'regular_near', 'regular_not_near' or 'lost' for one stored neighbour record.
    Regular: reached the horizon, relative energy error at most 1e-9, MEGNO finite and at most 3.
    Near: stored excursion over the horizon at most c_lin times the stored linear excursion."""
    h = (rec.get("horizons") or {}).get(str(int(horizon)))
    if rec.get("status") == "error" or h is None or not h.get("alive"):
        return "lost"
    if h.get("energy_err", rec.get("energy_err", 0.0)) > ENERGY_MAX:
        return "lost"
    mg = h["megno"]
    if not math.isfinite(mg) or mg > MEGNO_MAX:
        return "lost"
    if not near_on:
        return "regular_near"
    lin = rec["linear"][str(int(horizon))]["excursion"]          # a missing value raises: never a default
    return "regular_near" if h["excursion"] <= c_lin * float(lin) else "regular_not_near"


def rho50_from_curve(rhos, shares, censor=3.0):
    """Measured radius: going up the ladder, the lowest pair of consecutive rungs (a, b) with
    share(a) >= 1/2 > share(b); rho_50 = exp(ln a + w (ln b - ln a)), w = (s_a - 1/2) / (s_a - s_b).
    Code 0 inside the ladder; -1 (value = smallest rung / 3) when the share is below 1/2 at the
    smallest rung; +1 (value = largest rung x 3) when it never falls through 1/2."""
    o = np.argsort(rhos)
    r, s = np.asarray(rhos, float)[o], np.asarray(shares, float)[o]
    if s[0] < 0.5:
        return float(r[0] / censor), -1
    for i in range(len(r) - 1):
        if s[i] >= 0.5 > s[i + 1]:
            w = (s[i] - 0.5) / (s[i] - s[i + 1])
            return float(math.exp(math.log(r[i]) + w * (math.log(r[i + 1]) - math.log(r[i])))), 0
    return float(r[-1] * censor), 1


# ------------------------------------------------------------------------------------------------
# scoring (definitions of results/106_refine_judge/frozen_candidates.md section 1)
# ------------------------------------------------------------------------------------------------
class Scored:
    """ids; rho50, code per orbit; pairs (orbit index, rung, share)."""

    def __init__(self, ids, rho50, code, pair_orbit, pair_rho, pair_share):
        self.ids = list(ids)
        self.n = len(self.ids)
        self.rho50 = np.asarray(rho50, float)
        self.code = np.asarray(code, int)
        self.po = np.asarray(pair_orbit, int)
        self.pr = np.asarray(pair_rho, float)
        self.ps = np.asarray(pair_share, float)
        self.near = np.abs(np.log10(self.pr / self.rho50[self.po])) <= 0.5 + 1e-12

    def x(self, pred):
        p = np.broadcast_to(np.asarray(pred, float), (self.n,))
        ok = (self.code == 0) & np.isfinite(p) & (p > 0)
        out = np.full(self.n, np.nan)
        out[ok] = np.log10(self.rho50[ok] / p[ok])
        return out

    def near_counts(self, pred, mask=None):
        p = np.broadcast_to(np.asarray(pred, float), (self.n,))[self.po]
        ok = self.near & ~np.isnan(p)
        if mask is not None:
            ok = ok & np.asarray(mask, bool)[self.po]
        right = ok & ((self.pr <= p) == (self.ps >= 0.5))
        return int(ok.sum()), int(right.sum())

    def stats(self, pred, mask=None):
        m = np.ones(self.n, bool) if mask is None else np.asarray(mask, bool)
        x = self.x(pred)[m]
        x = x[~np.isnan(x)]
        n, k = self.near_counts(pred, m)
        out = {"orbits": int(m.sum()), "scored": int(len(x)), "near_pairs": n, "near_right": k,
               "near_acc": k / n if n else float("nan")}
        if len(x):
            p16, med, p84 = np.percentile(x, [16, 50, 84])
            out.update(median_x=float(med), half_width=float((p84 - p16) / 2), sd_x=float(np.std(x, ddof=1)) if len(x) > 1 else float("nan"),
                       within_factor_2=int((np.abs(x) <= math.log10(2)).sum()),
                       generous_factor_3=int((x < -math.log10(3)).sum()), strict_factor_3=int((x > math.log10(3)).sum()))
        p = np.broadcast_to(np.asarray(pred, float), (self.n,))[m]
        ok = np.isfinite(p) & (self.code[m] == 0)
        if ok.sum() > 2 and np.ptp(p[ok]) > 0:
            out["rank_corr"] = spearman(p[ok], self.rho50[m][ok])
        return out

    def best_single_radius(self, mask=None):
        r = np.unique(self.pr)
        cuts = np.concatenate([[r[0] / 2], np.sqrt(r[:-1] * r[1:]), [2 * r[-1]]])
        return float(max(cuts, key=lambda c: self.near_counts(float(c), mask)[1]))


def ranks(a):
    a = np.asarray(a, float)
    o = np.argsort(a, kind="mergesort")
    r = np.empty(len(a))
    r[o] = np.arange(len(a), dtype=float)
    # average ranks of ties
    for v in np.unique(a):
        m = a == v
        if m.sum() > 1:
            r[m] = r[m].mean()
    return r


def spearman(a, b):
    ra, rb = ranks(a), ranks(b)
    if ra.std() == 0 or rb.std() == 0:
        return float("nan")
    return float(np.corrcoef(ra, rb)[0, 1])


def partial_spearman(a, b, controls):
    """Rank correlation of a and b after removing, by least squares on ranks, the ranks of each
    column of `controls` (n, p)."""
    ra, rb = ranks(a), ranks(b)
    Z = np.column_stack([np.ones(len(ra))] + [ranks(c) for c in np.atleast_2d(np.asarray(controls, float).T)])
    ea = ra - Z @ np.linalg.lstsq(Z, ra, rcond=None)[0]
    eb = rb - Z @ np.linalg.lstsq(Z, rb, rcond=None)[0]
    if ea.std() < 1e-12 or eb.std() < 1e-12:
        return float("nan")
    return float(np.corrcoef(ea, eb)[0, 1])


# ------------------------------------------------------------------------------------------------
# linear frame of one orbit, written from the definitions (experiment 101 section 3.1;
# frozen_candidates.md section 1; experiment 113 README section 8 for E_lin)
# ------------------------------------------------------------------------------------------------
G = 2048
N_FINE = 32768
N_NOISE = 8                          # random tangent directions tried at phases where the tangent vanishes
PAIRS = ((0, 1), (0, 2), (1, 2))


def _stretch(q):
    """g = (sum over pairs of r_ij^-2)^(-3/4) for positions q (..., 3, 2)."""
    s = 0.0
    for i, j in PAIRS:
        s = s + 1.0 / np.sum((q[..., j, :] - q[..., i, :]) ** 2, axis=-1)
    return s ** (-0.75)


def _field(x, masses):
    """Right-hand side of the equations of motion at state x (12,): (v, a)."""
    q, v = x[:6].reshape(3, 2), x[6:].reshape(3, 2)
    a = np.zeros((3, 2))
    for i in range(3):
        for j in range(3):
            if i != j:
                d = q[j] - q[i]
                a[i] += masses[j] * d / np.linalg.norm(d) ** 3
    return np.concatenate([v.ravel(), a.ravel()])


def _shape_jacobian(x, ell):
    """d (r12, r13, r23) / d state, divided by ell: (3, 12)."""
    q = x[:6].reshape(3, 2)
    S = np.zeros((3, 12))
    for a, (i, j) in enumerate(PAIRS):
        d = q[j] - q[i]
        r = np.linalg.norm(d)
        S[a, 2 * j:2 * j + 2] = d / r
        S[a, 2 * i:2 * i + 2] = -d / r
    return S / ell


def linear_frame(orb, omega, eval_step=1, n_angle=180):
    """One period of the linear-order variational equations of one planar orbit.

    orb: the dict `orb` of a prep.jsonl row (state0, masses, period, relative_rotation, ell, u).
    omega: the two stored stability angles (turns per period).
    Returns c (G, 2, 4) complex, w (G,), sigma (2,), kappa_exact, and the linear-order shape
    functional in three versions (points (h_1, h_2) >= 0 such that a motion with linear-order mode
    amplitudes (a_1, a_2) has the largest linear-order shape excursion 2 max (a_1 h_1 + a_2 h_2)):
      pts_perp   the part orthogonal to the tangent of the reference shape curve (the definition
                 of experiment 113); phases where the tangent is shorter than 1e-6 of its largest
                 length over the orbit are left out and counted
      pts_full   the whole linear-order change of the shape, tangent part included
      pts_perp_all   as pts_perp but with every evaluated phase kept, the tangent direction taken
                 from the computed (possibly rounding-level) tangent, as experiment 113 does
      pts_turn   pts_perp, and at the left-out phases the whole linear-order change (at a turning
                 point of the shape curve the distance from the curve is the whole displacement)
      pts_noise  N_NOISE versions of pts_perp_all in which the tangent direction at the left-out
                 phases is a random unit vector: what rounding can do to experiment 113's value
    """
    from rfi import dynamics as dyn
    from rfi import neighbourhood as nb
    masses = np.asarray(orb["masses"], dtype=float)
    x0 = np.asarray(orb["state0"], dtype=float)
    T, theta, ell, u = float(orb["period"]), float(orb["relative_rotation"]), float(orb["ell"]), float(orb["u"])
    # stretched time s with ds = dt / g; G phases equally spaced in s
    fine = dyn.propagate(x0, masses, T, 2, grid=T * np.arange(N_FINE + 1) / N_FINE)
    gf = _stretch(fine[:, :6].reshape(-1, 3, 2))
    s = np.concatenate([[0.0], np.cumsum(0.5 * (1.0 / gf[1:] + 1.0 / gf[:-1]))])
    tfrac = np.interp(np.arange(G) * s[-1] / G, s, np.arange(N_FINE + 1) / N_FINE)
    # state and linearised flow at the G phases and at T
    ta = dyn.integrator(2, 1, 0, 1e-18)
    ta.time = 0.0
    ta.pars[:] = masses
    ta.state[:12] = x0
    ta.state[12:] = np.eye(12).ravel()
    grid = np.concatenate([tfrac, [1.0]]) * T
    res = np.asarray(ta.propagate_grid(grid)[-1])
    X, Phi = res[:, :12], res[:, 12:].reshape(-1, 12, 12)
    w = _stretch(X[:G, :6].reshape(-1, 3, 2))           # dt = g ds: weight of a phase in time
    w = w / w.sum()
    # symplectic form Omega(a, b) = sum_i m_i (a_q,i . b_v,i - a_v,i . b_q,i) = a^T J b
    W = np.diag(np.repeat(masses, 2))
    Z = np.zeros((6, 6))
    J = np.block([[Z, W], [-W, Z]])
    M = dyn.rotation_matrix(-theta, 2) @ Phi[G]
    ev, V = np.linalg.eig(M)
    modes, sigma, taken = [], [], []
    for j in range(2):
        target = np.exp(2j * np.pi * float(omega[j]))
        cand = [i for i in range(12) if i not in taken]
        i = min(cand, key=lambda i_: abs(ev[i_] - target))
        taken.append(i)
        v = V[:, i]
        kr = float(v.real @ J @ v.imag)
        sigma.append(1 if kr > 0 else -1)
        modes.append(v / math.sqrt(2.0 * abs(kr)))       # Omega(Re v, Im v) = sigma / 2
    modes = np.array(modes)                              # (2, 12)
    eig_miss = max(abs(ev[i] - np.exp(2j * np.pi * float(omega[j]))) for j, i in enumerate(taken))
    c = np.empty((G, 2, 4), dtype=complex)
    for g_ in range(G):
        B = nb.normal_basis(X[g_], masses, 2, ell, u)
        if B.shape[1] != 4:
            raise RuntimeError("the reduced normal space is not 4-dimensional")
        c[g_] = (B.T @ J @ Phi[g_] @ modes.T).T
    kappa = float((((np.abs(c) ** 2).sum(axis=(1, 2))) / 4.0) @ w)
    # linear-order shape functional
    idx = np.arange(0, G, eval_step)
    tang = np.empty((len(idx), 3))
    US = np.empty((len(idx), 2, 3), dtype=complex)       # S Phi v_j
    for a, g_ in enumerate(idx):
        S = _shape_jacobian(X[g_], ell)
        tang[a] = S @ _field(X[g_], masses)
        US[a] = (S @ Phi[g_] @ modes.T).T
    tn = np.linalg.norm(tang, axis=1)
    degenerate = (tn < 1e-6 * tn.max()) | (tn == 0.0)
    ang = np.pi * (np.arange(n_angle) + 0.5) / n_angle
    perp, perp_all, full, turn = [], [], [], []
    noise = [[] for _ in range(N_NOISE)]
    rng = np.random.default_rng([SEED, 7])
    tnoise = rng.standard_normal((N_NOISE, 3))
    tnoise /= np.linalg.norm(tnoise, axis=1)[:, None]
    # unit vectors n on a half sphere (the sign of n does not matter)
    k = np.arange(1500) + 0.5
    zz = k / 1500
    rr = np.sqrt(1 - zz * zz)
    ph = k * math.pi * (3.0 - math.sqrt(5.0))
    sph = np.column_stack([rr * np.cos(ph), rr * np.sin(ph), zz])

    def in_plane(t, us):
        """|n . S Phi v_j| for unit vectors n orthogonal to the unit vector t (n_angle directions)."""
        e1 = np.cross(t, [1.0, 0.0, 0.0] if abs(t[0]) < 0.9 else [0.0, 1.0, 0.0])
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(t, e1)
        nvec = np.outer(np.cos(ang), e1) + np.outer(np.sin(ang), e2)
        return np.abs(nvec @ us.T)

    for a in range(len(idx)):
        hf = np.abs(sph @ US[a].T)                       # (1500, 2): the whole linear-order change
        full.append(hf)
        if tn[a] > 0:
            h = in_plane(tang[a] / tn[a], US[a])
            perp_all.append(h)
        if degenerate[a]:
            turn.append(hf)
            for i in range(N_NOISE):
                noise[i].append(in_plane(tnoise[i], US[a]))
        else:
            perp.append(h)
    P = pareto(np.concatenate(perp)) if perp else np.zeros((1, 2))
    out = {"c": c, "w": w, "sigma": np.array(sigma), "kappa_exact": kappa, "eig_miss": float(eig_miss),
           "n_eval_phases": int(len(idx)), "n_degenerate_phases": int(degenerate.sum()),
           "degenerate_index": idx[degenerate], "tangent_norm_ratio_min": float(tn.min() / tn.max()),
           "pts_perp": P,
           "pts_perp_all": pareto(np.concatenate(perp_all)) if perp_all else np.zeros((1, 2)),
           "pts_full": pareto(np.concatenate(full)),
           "pts_turn": pareto(np.concatenate([P] + turn)) if turn else P,
           "pts_noise": [pareto(np.concatenate([P] + nz)) if nz else P for nz in noise]}
    return out


def pareto(h):
    """The points of h (n, 2), all >= 0, that no other point dominates in both coordinates.
    The largest a_1 h_1 + a_2 h_2 for a_1, a_2 >= 0 is always attained on this subset."""
    h = np.asarray(h, float)
    o = np.lexsort((-h[:, 1], -h[:, 0]))                 # h_1 descending, then h_2 descending
    h = h[o]
    best = np.maximum.accumulate(h[:, 1])
    keep = np.ones(len(h), bool)
    keep[1:] = h[1:, 1] > best[:-1]
    return h[keep]


def geo_cloud(c, w):
    """The fixed cloud of rays of rho_geo: linear-order mode amplitudes a (rays, 2) = |xi . c_j(phi)|
    per unit distance and normalised ray weights. 128 directions of
    numpy.random.default_rng([20261228, 1]), every second of the 2,048 phases, phase weights."""
    xi = np.random.default_rng([20261228, 1]).standard_normal((128, 4))
    xi /= np.linalg.norm(xi, axis=1)[:, None]
    cc, ww = np.asarray(c)[::2], np.asarray(w, float)[::2]
    proj = np.abs(np.einsum("gjk,dk->gdj", cc, xi)).reshape(-1, 2)
    wt = np.repeat(ww, 128)
    return proj, wt / wt.sum()


def level_at_half_weight(values, wt):
    """The value that rays of weight 1/2 reach or exceed (rule of step 4 of rho_geo): values sorted
    in decreasing order (stable sort), the earliest position at which the cumulated weight reaches
    1/2 x (1 - 1e-12)."""
    o = np.argsort(-np.asarray(values, float), kind="mergesort")
    cw = np.cumsum(np.asarray(wt, float)[o])
    i = int(np.searchsorted(cw, 0.5 * cw[-1] * (1.0 - 1e-12), side="left"))
    return float(np.asarray(values, float)[o][min(i, len(o) - 1)])


def ray_excursions(c, w, pts):
    """A(a) = 2 max over the points of (a_1 h_1 + a_2 h_2) for every ray of the cloud, and the weights."""
    a, wt = geo_cloud(c, w)
    A = np.full(len(a), -np.inf)
    for i in range(0, len(pts), 64):
        np.maximum(A, 2.0 * (a @ pts[i:i + 64].T).max(axis=1), out=A)
    return A, wt


def E_lin(c, w, pts):
    A, wt = ray_excursions(c, w, pts)
    return level_at_half_weight(A, wt)
