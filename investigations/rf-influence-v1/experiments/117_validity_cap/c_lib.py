"""Experiment 117: the normal-form cap as a defined quantity. Shared helpers.

DEVELOPMENT PHASE, exploratory. Nothing here is frozen and nothing here is a test result.

What this module touches
------------------------
- Stored files of the six development sets, read-only: the Lagrange development set
  (results/113_lagrange_dev, results/111_lagrange_rehearsal), the master table of experiment 104,
  the predictions of experiment 106, the tables of experiment 115 (frames.csv, radii.csv,
  share_curves.csv), the stored linear frames of experiment 113 and the stored preparation rows
  (prep.jsonl) of the five catalogue development sets.
- It never sets RFI_UNSEAL_LOCKBOX (and refuses to run if it is set), opens no file under
  data/*/sealed/, loads no catalogue and never calls lagrange_family.test_list().
- Nothing of the families hier114 and hpro114 is read: no file of experiments 114 and 116 or of
  their results folders is opened or imported.
- The candidate files of the coming test are searched as text for id strings only, through the
  guard of experiment 115 (v_lib.assert_not_reserved), to refuse such orbits. No id is printed.
- Code of other experiments is imported read-only with bytecode writing switched off: src/rfi
  (normal_form, dynamics, neighbourhood), experiments/115_lagrange_verify (v_lib: guards, scoring;
  v_data: assembled tables), experiments/106_refine_judge/candidates.py and
  experiments/111_lagrange_rehearsal/lagrange_family.py through v_lib.
- One function of rfi.normal_form is wrapped IN MEMORY ONLY (flow_jet, by `cached_flow_jet`), so
  that two charts at one base point share one integration. No file of src/rfi is changed.
"""
from __future__ import annotations

import os
import sys

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
sys.dont_write_bytecode = True
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_k] = "1"
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. Experiment 117 is development work and never unseals.")

import itertools  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import pathlib  # noqa: E402
import re  # noqa: E402

import numpy as np  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "results" / "117_validity_cap"
SECT = OUT / "sections"
E115 = ROOT / "experiments" / "115_lagrange_verify"
for _p in (ROOT / "src", E115, HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import v_lib as V  # noqa: E402  (experiment 115, read-only: guards, scoring, rank correlations)

for _bad in ("114_unseen_family", "116_hier_dev"):
    if any(_bad in p for p in sys.path):
        raise SystemExit("REFUSED: a folder of the families hier114 / hpro114 is on the import path")

BANNER = ("DEVELOPMENT PHASE (experiment 117, the normal-form cap as a defined quantity); exploratory; "
          "nothing here is a test result and nothing is frozen.")
MAX_WORKERS = 3
SEED = 20270117                      # seed of every random step of this experiment
P_SECTIONS = 16                      # sections per orbit, equally spaced in the stretched time
G = 2048                             # phases of the campaign's grid (experiment 101)
N_FINE = 32768
SET_ORDER = V.SET_ORDER              # opened, R4, pilot2, R3, R2b
ALL_SETS = ("lagrange",) + tuple(SET_ORDER)

#: resonance vectors of the quadratic (order 1, 3) and cubic (order 2, 4) terms, fixed order
K_QUAD = ((1, 0), (0, 1), (3, 0), (0, 3), (2, 1), (2, -1), (1, 2), (1, -2))
K_CUB = __import__("validity_cap").K_CUB


def workers(n):
    n = int(n)
    if not 1 <= n <= MAX_WORKERS:
        raise SystemExit(f"REFUSED: {n} workers; this experiment runs with 1 to {MAX_WORKERS} worker processes")
    return n


def safe_name(oid):
    return re.sub(r"[^A-Za-z0-9._-]", "_", str(oid))


def write_json(path, obj):
    V.write_json(path, obj)


def fmt(x, nd=2, sign=False):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "-"
    return f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"


def sig(x, n=3):
    if x is None or not math.isfinite(float(x)):
        return "-"
    return f"{float(x):.{n}g}"


# ------------------------------------------------------------------------------------------------
# the orbits: 55 linearly stable Lagrange development orbits and 307 catalogue development orbits
# ------------------------------------------------------------------------------------------------
def items():
    """One dict per development orbit: set, id, work (the reference state the stored twist was
    computed from), orb (ell, u, state0, ...), the stored twist fields, K and m. Reserved test
    orbits are refused by the guards of experiment 115."""
    import pandas as pd
    out = []
    prep = {p["id"]: p for p in V.read_jsonl(V.R113 / "dev_prep.jsonl")}
    for p in V.read_jsonl(V.R111 / "pilot_prep.jsonl"):
        prep[p["id"]] = p
    for rid, p in sorted(prep.items()):
        if (p.get("label_record") or p.get("label") or {}).get("verdict") != "stable":
            continue
        g = p["given"]
        V.assert_lagrange_allowed(rid, (g["beta"], g["q_m3_over_m2"], g["eccentricity"]))
        assert p["twist"]["status"] == "ok"
        out.append({"set": "lagrange", "id": rid, "work": p["work"], "orb": p["orb"], "twist": _slim(p["twist"]), "K": 1, "m": (0, 0),
                    "given": {"beta": g["beta"], "q": g["q_m3_over_m2"], "e": g["eccentricity"]}})
    master = pd.read_parquet(V.R104 / "dev_orbits.parquet")
    pred = pd.read_csv(V.R106 / "predictions.csv").set_index(["set", "orbit_id"])
    cat_ids = set()
    for name in SET_ORDER:
        rows = master[master["set"] == name]
        if name == "R2b":
            rows = rows[rows["turns_slow_angle"] >= 20.0]
        pr = {r["id"]: r for r in V.read_jsonl(V.CATALOGUE_SETS[name] / "prep.jsonl") if r.get("status") == "ok"}
        for oid in rows["orbit_id"]:
            p = pr[oid]
            assert p["twist"]["status"] == "ok"
            cat_ids.add(oid)
            out.append({"set": name, "id": oid, "work": p["work"], "orb": p["orb"], "twist": _slim(p["twist"]),
                        "K": int(pred.loc[(name, oid), "K"]), "m": (int(pred.loc[(name, oid), "m_1"]), int(pred.loc[(name, oid), "m_2"]))})
    V.assert_not_reserved(cat_ids)
    return out


def _slim(tw):
    return {k: tw.get(k) for k in ("omega", "sigma", "tau", "action_unit", "h2_max", "h3_max")}


# ------------------------------------------------------------------------------------------------
# sections of an orbit: phases equally spaced in the stretched time of experiment 101
# ------------------------------------------------------------------------------------------------
def stretched_phases(orb, n=P_SECTIONS):
    """Time fractions t_g / T of n phases equally spaced in the stretched time s (ds = dt / g,
    g = (sum over pairs of r_ij^-2)^(-3/4), from N_FINE equal time steps), starting at the
    record's starting state, and their time weights (proportional to g at the phase, sum 1).
    For n = 2,048 the fractions are those of the campaign's grid (experiment 101, v_lib.linear_frame)."""
    from rfi import dynamics as dyn
    masses = np.asarray(orb["masses"], dtype=float)
    x0 = np.asarray(orb["state0"], dtype=float)
    T = float(orb["period"])
    fine = dyn.propagate(x0, masses, T, 2, grid=T * np.arange(N_FINE + 1) / N_FINE)
    gf = V._stretch(fine[:, :6].reshape(-1, 3, 2))
    s = np.concatenate([[0.0], np.cumsum(0.5 * (1.0 / gf[1:] + 1.0 / gf[:-1]))])
    tf = np.interp(np.arange(n) * s[-1] / n, s, np.arange(N_FINE + 1) / N_FINE)
    w = np.interp(tf, np.arange(N_FINE + 1) / N_FINE, gf)
    return tf, w / w.sum()


def weighted_median(values, weights):
    """The value that sections of weight 1/2 reach or exceed (the rule of step 4 of rho_geo)."""
    return V.level_at_half_weight(np.asarray(values, float), np.asarray(weights, float))


# ------------------------------------------------------------------------------------------------
# the chart of the neighbour draw: a frame of rfi.normal_form built with the scale-free norm
# ------------------------------------------------------------------------------------------------
def reduced_mass_matrix(masses):
    """M_red (2 x 2): sum_i m_i |q_i|^2 = Q^T (M_red x I_2) Q in the centre-of-mass frame, with
    Q_i = r_i - r_3 (the reduced coordinates of rfi.normal_form)."""
    m1, m2, m3 = (float(x) for x in masses)
    mt = m1 + m2 + m3
    return np.array([[m1 - m1 * m1 / mt, -m1 * m2 / mt], [-m1 * m2 / mt, m2 - m2 * m2 / mt]])


def norm_chart_matrix(masses, ell, u):
    """Linear symplectic map A (8 x 8) of the reduced canonical coordinates x = (Q1, Q2, P1, P2) such
    that |A dx|^2 = M ell u |dx|_sf^2, |.|_sf the scale-free norm of rfi.neighbourhood:
    A = diag(a C, C^-T / a) x I_2 with C^T C = M_red and a = sqrt(u / ell)."""
    Mr = reduced_mass_matrix(masses)
    C = np.linalg.cholesky(Mr).T                         # C^T C = M_red
    a = math.sqrt(float(u) / float(ell))
    A = np.zeros((8, 8))
    A[:4, :4] = np.kron(a * C, np.eye(2))
    A[4:, 4:] = np.kron(np.linalg.inv(C).T / a, np.eye(2))
    return A


def make_norm_frame(x0, masses, ell, u):
    """A frame of rfi.normal_form at the point x0 (reduced canonical coordinates) whose section is
    the reduced normal space of the neighbour draw: tangent to the level of energy and angular
    momentum and orthogonal, IN THE SCALE-FREE NORM, to the flow and rotation directions; the
    level is restored along G^-1 grad H, G^-1 grad L (G the matrix of the norm). It is the frame
    that rfi.normal_form.Frame builds, built in the coordinates A x in which the scale-free norm is
    the Euclidean one. A is symplectic, so the chart is symplectic for the standard form exactly
    as the default one is (the object records the form it has, attribute JS)."""
    from rfi import normal_form as nf
    A = norm_chart_matrix(masses, ell, u)
    Ai = np.linalg.inv(A)
    fr = nf.Frame.__new__(nf.Frame)
    fr.x0 = np.asarray(x0, dtype=float).copy()
    fr.masses = np.asarray(masses, dtype=float)
    fr.H0, H1, fr.H2, fr.H3 = nf.hamiltonian_jet(fr.x0, fr.masses)
    fr.L0 = nf.ang_mom(fr.x0)
    fr.gH, fr.gL = H1, nf.grad_ang_mom(fr.x0)
    fr.X, fr.xi = nf.JC @ fr.gH, nf.JC @ fr.gL
    # the same construction as nf.Frame.__init__ (default section), in the coordinates y = A x:
    # covectors go with A^-T, vectors with A
    gH, gL = Ai.T @ fr.gH, Ai.T @ fr.gL
    X, xi = A @ fr.X, A @ fr.xi
    n4 = np.column_stack([gH, gL, X, xi])
    if np.linalg.matrix_rank(n4, tol=1e-9 * np.linalg.norm(n4)) < 4:
        raise RuntimeError("X, xi, grad H, grad L are dependent (relative equilibrium?)")
    q, _ = np.linalg.qr(n4)
    proj = np.eye(8) - q @ q.T
    e1 = proj[:, int(np.argmax(np.linalg.norm(proj, axis=0)))]
    e1 = e1 / np.linalg.norm(e1)
    f1 = nf.JC.T @ e1
    proj2 = proj - np.outer(e1, e1) - np.outer(f1, f1)
    e2 = proj2[:, int(np.argmax(np.linalg.norm(proj2, axis=0)))]
    e2 = e2 / np.linalg.norm(e2)
    f2 = nf.JC.T @ e2
    W0 = np.column_stack([e1, e2, f1, f2])
    ker = np.column_stack([fr.X, fr.xi])
    fr.E = np.vstack([X, xi]) @ A                         # section covectors, acting on x
    fr.W = Ai @ W0
    fr.N = Ai @ np.column_stack([gH, gL])                 # = G^-1 (grad H, grad L) up to a factor
    fr.JS = fr.W.T @ nf.JC @ fr.W
    fr.Pi = np.linalg.inv(np.column_stack([fr.W, fr.N, ker]))[:4]
    fr.MN = np.column_stack([fr.gH, fr.gL]).T @ fr.N
    fr.default_section = False
    return fr


_FLOW_CACHE = {}


def cached_flow_jet():
    """Wrap rfi.normal_form.flow_jet in this process so that the last call is remembered: the two
    charts at one base point then share one integration of the order-3 variational equations."""
    from rfi import normal_form as nf
    if getattr(nf.flow_jet, "_exp117_cached", False):
        return
    orig = nf.flow_jet

    def flow_jet(x0, masses, T, order=3, tol=1e-18, with_T=True):
        key = (np.asarray(x0, float).tobytes(), np.asarray(masses, float).tobytes(), float(T), int(order), float(tol), bool(with_T))
        if _FLOW_CACHE.get("key") != key:
            _FLOW_CACHE["key"], _FLOW_CACHE["val"] = key, orig(x0, masses, T, order, tol, with_T)
        v = _FLOW_CACHE["val"]
        return tuple(np.array(a, copy=True) if isinstance(a, np.ndarray) else a for a in v)

    flow_jet._exp117_cached = True
    nf.flow_jet = flow_jet


def base_point(work, shift=0.0, tol=1e-18):
    """The reduced state at the fraction `shift` of the period after the record's starting state,
    refined as rfi.normal_form.analyse does (Newton on the reduced return map). Returns
    (x0, T, theta, info)."""
    from rfi import dynamics as dyn
    from rfi import normal_form as nf
    masses = [float(m) for m in work["masses"]]
    x0 = nf.to_reduced(dyn.flatten(work["q0"], work["v0"]), masses)
    T, theta = float(work["period"]), float(work["relative_rotation"])
    if shift:
        x0 = nf.flow(x0, masses, float(shift) * T, tol)
    x0, T, theta, info = nf.refine(x0, masses, T, theta, tol, section=None)
    return x0, T, theta, info


def jets_at(work, orb, shift=0.0, tol=1e-18, charts=("default", "norm")):
    """Order-3 jets of the reduced return map at one base point, in the default chart of
    rfi.normal_form and in the chart of the neighbour draw. Returns {chart: jet dict}, masses."""
    from rfi import normal_form as nf
    cached_flow_jet()
    x0, T, theta, info = base_point(work, shift, tol)
    masses = [float(m) for m in work["masses"]]
    out = {}
    for ch in charts:
        fr = nf.Frame(x0, masses, None) if ch == "default" else make_norm_frame(x0, masses, float(orb["ell"]), float(orb["u"]))
        out[ch] = nf.reduced_map_jet(fr, T, theta, tol)
    return out


# ------------------------------------------------------------------------------------------------
# the normalising change of variables, written out (validity_cap.py holds the definition)
# ------------------------------------------------------------------------------------------------
def coefficients(jet):
    """Complex coefficient tensors of the normalising change of variables of one jet, through
    validity_cap.normalising_map, with the per-vector tables in the fixed order K_QUAD, K_CUB."""
    import validity_cap as VC
    c = VC.normalising_map(jet["P1"], jet["P2"], jet["P3"], jet["JS"])
    tq = {k: [0.0, math.inf] for k in K_QUAD}
    tc = {k: [0.0, math.inf] for k in K_CUB}
    for t in c["terms"]:
        d = tq if t["degree"] == 2 else tc
        e = d[t["k"]]
        e[0], e[1] = max(e[0], t["h"]), min(e[1], t["divisor"])
    c["quad_h"] = np.array([tq[k][0] for k in K_QUAD])
    c["quad_div"] = np.array([tq[k][1] for k in K_QUAD])
    c["cub_h"] = np.array([tc[k][0] for k in K_CUB])
    c["cub_div"] = np.array([tc[k][1] for k in K_CUB])
    return c


def load_section_file(set_name, oid):
    z = np.load(SECT / f"{set_name}__{safe_name(oid)}.npz", allow_pickle=False)
    return {k: z[k] for k in z.files}


def stored_frame(set_name, oid):
    """Mode projections c (2048, 2, 4) and phase weights w (2048,) stored by experiment 113."""
    if set_name == "lagrange":
        p = V.R113 / "linear_frames" / f"{safe_name(oid)}.npz"
    else:
        p = V.R113 / "catalogue_frames" / f"{set_name}__{safe_name(oid)}.npz"
    z = np.load(p, allow_pickle=False)
    return z["c"], z["w"]
