"""Stage G of experiments/080_lockbox: procedure P1 (H-boundary) and its label-only baselines.

P1 is run exactly as defined, by calling experiments/030_boundary_surrogate/p1_procedure.py
(function `run`: label-free farthest-point anchors over the family's mass points, the usable-
anchor rule, the quintic polyharmonic spline of (a, b), the exact margin formula). The (a, b) of
the anchors are the rung-0 values of stage A. The label-only baselines are those of
experiments/030_boundary_surrogate/bs_run.py (`baseline_rows`: cross-validated logistic
regression, nearest neighbours, boosted trees, a small neural network, a support-vector machine;
`surrogate_rows` with target "label": the same spline and least-squares polynomials fitted to
the label), on the same anchors and their labels only, in the variables of P1.

Nothing of the three 030 files is changed. bs_run.py reads its table through a module-level
cache (`bs_run._T`); this module fills that cache with the family's own table and grid, which
is the only way to use bs_run.py on another family without editing it.

Scores: on all non-anchor orbits with a decided verdict of labeller A (rung 0). Boundary
location error (bs_lib.boundary_error) on the catalogue's mass grid, step from the config, using
only grid edges whose two ends are decided. An anchor without a decided verdict gives the
baselines the sign of its rung-0 margin as its label (counted in the output).
"""
from __future__ import annotations

import pathlib
import sys
import time
import warnings

import lockbox_lib as pl
from lockbox_lib import ROOT

import numpy as np  # noqa: E402

DIR030 = ROOT / "experiments" / "030_boundary_surrogate"
CODE_FILES = [DIR030 / f for f in ("p1_procedure.py", "p1_definition.json", "bs_run.py", "bs_lib.py")]
if str(DIR030) not in sys.path:
    sys.path.insert(0, str(DIR030))

import bs_lib as L  # noqa: E402
import bs_run as R  # noqa: E402
import p1_procedure as P1  # noqa: E402

BASELINE_VARSET = "logm_iso"        # the variables of P1 (030 README, "Matched baselines")


def _f(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return float("nan")
    return x


def family_rows(recs, lab):
    """Arrays over the family, sorted by id: masses, rung-0 (a, b) of the last run and of the
    run before it, closure of the last run, margin, verdict. `lab`: id -> row of labels.jsonl."""
    ids = sorted(r["id"] for r in recs)
    by = {r["id"]: r for r in recs}
    n = len(ids)
    out = {k: np.full(n, np.nan) for k in ("m1", "m2", "m3", "a", "b", "a_prev", "b_prev", "closure_last",
                                           "margin", "margin_err", "margin_rho")}
    verdict = []
    for i, oid in enumerate(ids):
        m, lb = by[oid]["masses"], lab.get(oid) or {}
        out["m1"][i], out["m2"][i], out["m3"][i] = m
        c, cp = lb.get("coeffs"), lb.get("coeffs_prev")
        if c is not None and len(c) == 2:
            out["a"][i], out["b"][i] = _f(c[0]), _f(c[1])
        if cp is not None and len(cp) == 2:
            out["a_prev"][i], out["b_prev"][i] = _f(cp[0]), _f(cp[1])
        out["closure_last"][i] = _f(lb.get("closure_last"))
        for k in ("margin", "margin_err", "margin_rho"):
            out[k][i] = _f(lb.get(k))
        verdict.append(str(lb.get("verdict")))
    out["id"] = np.array(ids)
    out["verdict"] = np.array(verdict)
    return out


def _labeller(rows):
    """The record p1_procedure.usable expects, from the stage A values (no integration here)."""
    def get(i):
        a, b = rows["a"][i], rows["b"][i]
        if not (np.isfinite(a) and np.isfinite(b)):
            return None
        ap, bp = rows["a_prev"][i], rows["b_prev"][i]
        clo = rows["closure_last"][i]
        return {"coeffs": [float(a), float(b)], "closure": float(clo) if not np.isnan(clo) else float("inf"),
                "coeffs_prev": [float(ap), float(bp)] if np.isfinite(ap) and np.isfinite(bp) else None}
    return get


def _name(row):
    m = [str(x) for x in row["model"]]
    if m[0] == "poly":
        return f"ls_poly{m[1]}"
    if m[0] == "rbf":
        return f"label_spline_{m[1]}"
    return "|".join(m)


def _protocol_strata(margin, y, pred, idx, strata):
    out = []
    for s in strata:
        k = np.array([pl.stratum_of(float(margin[i]), [s]) is not None for i in idx], dtype=bool)
        sub = idx[k]
        out.append({"stratum": s["name"], "n": int(len(sub)), "wrong": int((y[sub] != pred[sub]).sum())})
    return out


def evaluate(rows, hb, strata, extra=None):
    """Fit and score P1 and the baselines for every anchor size of the config.
    extra (optional): further mass points to score as a second test set ("postfreeze"): dict with
    masses (K, 3), stable (K,) bool, decided (K,) bool, margin (K,), a (K,), b (K,).
    Returns (results dict, arrays for hboundary_predictions.npz)."""
    t0 = time.time()
    if extra is not None and len(extra["masses"]) == 0:
        extra = None
    Mc = np.column_stack([rows["m1"], rows["m2"], rows["m3"]])
    N = len(Mc)
    decided_c = np.isin(rows["verdict"], ("stable", "unstable"))
    K = 0 if extra is None else len(extra["masses"])
    cat = lambda a, b, fill=np.nan: np.concatenate([a, b if extra is not None else np.zeros(0)])  # noqa: E731
    M = np.vstack([Mc, np.asarray(extra["masses"], float)]) if K else Mc
    margin = cat(rows["margin"], np.asarray(extra["margin"], float) if K else None)
    t = {"m1": M[:, 0], "m2": M[:, 1], "m3": M[:, 2],
         "a": cat(rows["a"], np.asarray(extra["a"], float) if K else None),
         "b": cat(rows["b"], np.asarray(extra["b"], float) if K else None),
         "margin": margin,
         "stable": np.concatenate([rows["margin"] > 0, np.asarray(extra["stable"], bool)]) if K else rows["margin"] > 0}
    decided = np.concatenate([decided_c, np.asarray(extra["decided"], bool)]) if K else decided_c
    mask = np.concatenate([decided_c, np.zeros(K, bool)])          # boundary: catalogue edges, decided ends
    grid = L.Grid(Mc[:, 0], Mc[:, 1], h=float(hb["grid_step"]))
    R._T.clear()
    R._T["t"], R._T["grid"] = t, grid
    norm = L.Normaliser(BASELINE_VARSET, Mc[:, 0], Mc[:, 1], Mc[:, 2])
    X = norm(M[:, 0], M[:, 1], M[:, 2])
    res = {"n_family": int(N), "n_decided": int(decided_c.sum()),
           "verdicts_family": {v: int((rows["verdict"] == v).sum()) for v in sorted(set(rows["verdict"].tolist()))},
           "grid_step": float(hb["grid_step"]), "grid_edges": int(len(grid.edges)),
           "true_boundary_edges": int(len(grid.boundary(t["stable"], mask))),
           "baseline_variables": BASELINE_VARSET, "n_extra": int(K), "sizes": {},
           "p1_constants": {"N_ANCHORS": P1.N_ANCHORS, "SECONDARY_SIZES": list(P1.SECONDARY_SIZES),
                            "KERNEL_POWER": P1.KERNEL_POWER, "TAIL_DEGREE": P1.TAIL_DEGREE,
                            "CLOSURE_MAX": P1.CLOSURE_MAX, "AGREE_REL": P1.AGREE_REL},
           "margin_bins_bs_lib": [float(x) if np.isfinite(x) else "inf" for x in L.MARGIN_BINS]}
    pred_out = {"id": rows["id"]}
    lab = _labeller(rows)
    for n in [int(x) for x in hb["anchor_sizes"]]:
        ts = time.time()
        pr = P1.run(Mc, lab, n=n)
        anc = np.asarray(pr["anchors"], int)
        is_anchor = np.zeros(N + K, bool)
        is_anchor[anc] = True
        stable_pred = np.asarray(pr["stable"], bool)
        a_hat, b_hat, m_hat = pr["a_hat"], pr["b_hat"], pr["margin_hat"]
        if K:
            px = P1.predict(pr["model"], M[N:])
            stable_pred = np.concatenate([stable_pred, px["stable"]])
            a_hat, b_hat, m_hat = (np.concatenate([u, w]) for u, w in ((a_hat, px["a_hat"]), (b_hat, px["b_hat"]),
                                                                       (m_hat, px["margin_hat"])))
        main = np.nonzero(decided & ~is_anchor & (np.arange(N + K) < N))[0]
        tests = {"nonanchor": main}
        if K:
            tests["postfreeze"] = N + np.nonzero(decided[N:])[0]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            p1 = {"model": "P1", "terms_per_coefficient": int(len(anc) + 6),
                  "scores": R.score_all(t, grid, stable_pred, tests, mask),
                  "rms_a": float(np.sqrt(np.mean((a_hat[main] - t["a"][main]) ** 2))) if len(main) else None,
                  "rms_b": float(np.sqrt(np.mean((b_hat[main] - t["b"][main]) ** 2))) if len(main) else None,
                  "rms_margin": float(np.sqrt(np.mean((m_hat[main] - margin[main]) ** 2))) if len(main) else None,
                  "diagnostics": pr["diagnostics"],
                  "protocol_strata": _protocol_strata(margin, t["stable"], stable_pred, main, strata)}
            specs = [("poly", d) for d in hb["label_poly_degrees"] if L.n_terms(d) * R.OVERSAMPLING <= len(anc)]
            specs += [("rbf", k) for k in hb["label_spline_kernels"]]
            brows = R.baseline_rows(X, anc, tests, mask) + R.surrogate_rows(X, anc, tests, mask, specs=specs,
                                                                            targets=("label",))
        base = {}
        for row in brows:
            name = _name(row)
            base[name] = {k: row[k] for k in ("scores", "size", "chosen", "note", "error") if k in row}
        ok = {k: v["scores"]["nonanchor"]["bal_acc"] for k, v in base.items()
              if "scores" in v and np.isfinite(v["scores"]["nonanchor"]["bal_acc"])}
        best = max(ok, key=lambda k: (ok[k], -list(base).index(k))) if ok else None
        bnd = {k: v["scores"]["nonanchor"]["boundary"] for k, v in base.items() if "scores" in v}
        size = {"n_requested": n, "n_anchors": int(len(anc)), "anchors_skipped_unusable": [int(i) for i in pr["skipped"]],
                "anchors_stable_label": int(t["stable"][anc].sum()),
                "anchors_without_decided_verdict": int((~decided[anc]).sum()),
                "n_test": int(len(main)),
                "test_stable": int(t["stable"][main].sum()), "test_unstable": int((~t["stable"][main]).sum()),
                "P1": p1, "baselines": base, "best_baseline": best,
                "best_baseline_bal_acc": ok.get(best) if best else None,
                "smallest_baseline_boundary": {
                    m: min(((b[m], k) for k, b in bnd.items() if np.isfinite(b[m])), default=(None, None))
                    for m in ("t2p_mean", "sym_mean")},
                "seconds": time.time() - ts}
        if K:
            okx = {k: v["scores"]["postfreeze"]["bal_acc"] for k, v in base.items()
                   if "scores" in v and np.isfinite(v["scores"]["postfreeze"]["bal_acc"])}
            size["best_baseline_postfreeze"] = max(okx, key=okx.get) if okx else None
            size["n_postfreeze_test"] = int(len(tests["postfreeze"]))
        res["sizes"][str(n)] = size
        pred_out[f"anchors_{n}"] = anc
        pred_out[f"a_hat_{n}"], pred_out[f"b_hat_{n}"], pred_out[f"margin_hat_{n}"] = a_hat, b_hat, m_hat
    res["seconds"] = time.time() - t0
    R._T.clear()
    return res, pred_out
