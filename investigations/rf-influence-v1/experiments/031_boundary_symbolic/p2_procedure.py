"""Procedure P2 (frozen): a short formula in the masses for the linear-stability boundary of one
family of repeating orbits continued in the masses. No free parameters: every setting is in
p2lib.FROZEN and in this file.

Usage (from the campaign root):
    .env/bin/python experiments/031_boundary_symbolic/p2_procedure.py dev        # development family
    .env/bin/python experiments/031_boundary_symbolic/p2_procedure.py lagrange   # exact Lagrange case
    .env/bin/python experiments/031_boundary_symbolic/p2_procedure.py table <csv> <tag> <h1> <h2>

`table` mode is the one to use on another family. The CSV has one row per orbit with columns
m1, m2, m3, a, b (a, b = reduced characteristic coefficients of the two non-trivial multiplier
pairs, from the labeller). P2 itself loads no catalogue and computes no monodromy matrix. Rows of
the TEST block may have a, b empty at fitting time: P2 reads a, b only on the TRAIN and VALID
blocks to produce the formula (`*_formula.json`), and reads the TEST rows only to score.

Steps (all fixed):
 1. Variables: x1 = m1/m3, x2 = m2/m3, mu_i = m_i/M, sigma2 = (m1 m2 + m2 m3 + m3 m1)/M^2,
    sigma3 = m1 m2 m3/M^3.
 2. Targets ("edge functions"): y_D = a^2 - 4(b - 2); where y_D >= 0: y_hi = 2 - rho_max,
    y_lo = 2 + rho_min. Linearly stable <=> all three positive. A target is fitted only if both
    signs occur in the training block (each at least max(5, 0.1 %) of the points); otherwise it
    keeps the sign it has there.
 3. Blocks, in the unit box of the family's mass points: split S8 (primary) = interleaved 8 x 8
    blocks, 32 train, 16 valid, 16 test; S2, S2r, S3, S3r = bands 40 / 20 / 40 % along m2 or m1,
    both directions (extrapolation checks). Each split is a separate fit.
 4. Search, per fitted target: two PySR searches (serial, deterministic, operators + - * / square,
    at most 20 nodes, 16 populations of 27, 300 iterations, 4000 seeded training points) with loss
    (tanh f - tanh(y/s))^2, one with s = median |y| on the training block ("q50"), one with
    s = median |y| over training points next to a sign change ("edge").
 5. Selection, per target: among the Pareto-front members of both searches, the smallest
    expression whose share of wrong signs on the valid block is within one standard error (over
    8 x 8 cells) of the best.
 6. Decision function: F = min over fitted targets of f_k; predicted linearly stable <=> F > 0.
 7. Scores on the test block: confusion table, balanced accuracy, boundary location error in
    grid steps (true -> predicted and predicted -> true; median, 95 %, max), and the same for the
    baselines, which are fitted on train + valid: majority; logistic regression on x1, x2 (one
    line); one conic per fitted target (logistic regression on quadratic features); 5 nearest
    neighbours; boosted trees as classifier and as regressor of the margin.
 8. Decision rule: see README.md, "Recommended frozen procedure P2".
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "src"))

import numpy as np
import pandas as pd

import p2lib as L

SPLITS = ("S8", "S2", "S2r", "S3", "S3r")
PRIMARY = "S8"
WORKERS = 4
RES = ROOT / "results" / "031_boundary_symbolic"


def true_margin(a, b):
    t = L.targets(a, b)
    D = t.y_D.values
    with np.errstate(invalid="ignore"):
        return np.where(D < 0, -np.sqrt(np.abs(D)), np.minimum(np.minimum(t.y_hi.values, t.y_lo.values), np.sqrt(np.abs(D))))


def prepare(df: pd.DataFrame, split_name: str, tag: str, outdir: pathlib.Path, h1: float, h2: float, variables=None, settings=None):
    """Build the search jobs of one split. Reads a, b on the train block only.
    settings (development variants only): {"sat_scale": one scale rule, "selection": rule}."""
    X = L.features(df.m1, df.m2, df.m3)
    variables = variables or L.FROZEN["variables"]
    block = L.split(split_name, df.m1.values, df.m2.values)
    has = np.isfinite(df.a.values) & np.isfinite(df.b.values)
    tg = L.targets(df.a.where(block != "test"), df.b.where(block != "test"))     # test rows -> NaN
    single = (settings or {}).get("sat_scale")
    rules = (single,) if single else L.FROZEN["sat_scales"]
    plan = dict(tag=tag, split=split_name, variables=list(variables), settings=settings, targets={})
    jobs = []
    rng = np.random.default_rng(L.FROZEN["seed"])
    for name in ("y_D", "y_hi", "y_lo"):
        y = tg[name].values
        tr = (block == "train") & np.isfinite(y) & has
        info = dict(n_train=int(tr.sum()))
        if tr.sum() == 0:
            info.update(active=False, constant_sign=0)
        elif not L.is_active(y[tr]):
            info.update(active=False, constant_sign=int(np.sign(np.median(y[tr]))))
        else:
            idx = np.flatnonzero(tr)
            if len(idx) > L.FROZEN["n_search"]:
                idx = np.sort(rng.choice(idx, L.FROZEN["n_search"], replace=False))
            info.update(active=True, scales={}, job_ids={})
            for rule in rules:
                s = L.sat_scale(df.m1.values, df.m2.values, y, h1, h2, tr, rule)
                jid = f"{tag}|{split_name}|{name}" + ("" if single else f"|{rule}")
                npz = outdir / (jid.replace("|", "__") + ".npz")
                np.savez(npz, X=X[variables].values[idx], names=np.array(variables), y=np.tanh(y[idx] / s))
                info["scales"][rule] = s
                info["job_ids"][rule] = jid
                jobs.append(dict(id=jid, npz=str(npz), kind="sat"))
        plan["targets"][name] = info
    return plan, jobs


def finish(df: pd.DataFrame, plan: dict, fronts: dict, h1: float, h2: float):
    """Selection on the valid block, decision function."""
    X = L.features(df.m1, df.m2, df.m3)
    block = L.split(plan["split"], df.m1.values, df.m2.values)
    cells = L.se_cells(df.m1.values, df.m2.values)
    tg_fit = L.targets(df.a.where(block != "test"), df.b.where(block != "test"))
    rule = (plan.get("settings") or {}).get("selection")
    F = np.full(len(df), np.inf)
    formula = dict(tag=plan["tag"], split=plan["split"], variables=plan["variables"], frozen=L.FROZEN, parts={})
    tables = {}
    n_eval = 0
    for name, info in plan["targets"].items():
        if not info["active"]:
            if info["constant_sign"] < 0:
                F = np.minimum(F, -1.0)
            formula["parts"][name] = dict(active=False, constant_sign=info["constant_sign"])
            continue
        y = tg_fit[name].values
        va = (block == "valid") & np.isfinite(y)
        tr = (block == "train") & np.isfinite(y)
        if va.sum() == 0:           # no validation points for this target: fall back to the training block
            va = tr
        cands, ev, secs = [], 0, 0.0
        for sr, jid in info["job_ids"].items():
            res = fronts[jid]
            ev += res["n_loss_evaluations"]
            secs += res["seconds"]
            cands += [dict(f, scale_rule=sr, scale=info["scales"][sr]) for f in res["front"]]
        n_eval += ev
        chosen, t = L.select_one_se(cands, X[va], {sr: np.tanh(y[va] / s) for sr, s in info["scales"].items()}, cells[va], "sat", rule)
        t["train_loss_full"] = [float(np.mean(L.loss_values(L.evaluate(e, X[tr]), np.tanh(y[tr] / sc), "sat"))) for e, sc in zip(t.equation, t.scale)]
        t["train_sign"] = [float(np.mean((L.evaluate(e, X[tr]) > 0) != (y[tr] > 0))) for e in t.equation]
        tables[name] = t
        f = L.evaluate(chosen["equation"], X)
        F = np.minimum(F, np.where(np.isfinite(f), f, -np.inf))
        formula["parts"][name] = dict(active=True, scale_rule=chosen["scale_rule"], scale=chosen["scale"], equation=chosen["equation"],
                                      size=int(chosen["size"]), n_constants=L.n_constants(chosen["equation"]),
                                      valid_sign=chosen["valid_sign"], valid_sign_se=chosen["valid_sign_se"],
                                      valid_loss=chosen["valid_loss"], n_candidates=int(len(t)),
                                      n_loss_evaluations=int(ev), seconds=secs)
    F = np.where(np.isfinite(F), F, 1.0)        # no target is negative anywhere: predicted stable
    formula["total_size"] = int(sum(p.get("size", 0) for p in formula["parts"].values()))
    formula["total_constants"] = int(sum(p.get("n_constants", 0) for p in formula["parts"].values()))
    formula["n_loss_evaluations"] = int(n_eval)
    formula["sha256"] = hashlib.sha256(json.dumps(formula["parts"], sort_keys=True).encode()).hexdigest()
    return formula, tables, F, block


BASELINES = ("majority", "logistic(x1,x2): one line", "conic per edge (logistic, quadratic features)", "5-NN(x1,x2)",
             "boosted trees (classifier)", "boosted trees (margin regression)")


def score_all(df, F, block, h1, h2, seed=0):
    """Scores of the formula and of the baselines on each block. Needs a, b on every scored row."""
    from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
    from sklearn.linear_model import LogisticRegression
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import PolynomialFeatures, StandardScaler
    Ft = true_margin(df.a.values, df.b.values)
    ok = np.isfinite(Ft)
    m1, m2 = df.m1.values[ok], df.m2.values[ok]
    Ft, Fp, blk = Ft[ok], F[ok], block[ok]
    tg = L.targets(df.a.values[ok], df.b.values[ok])
    Xb = np.column_stack([df.m1.values / df.m3.values, df.m2.values / df.m3.values])[ok]
    fit = blk != "test"
    ytr = Ft[fit] > 0
    preds = {"P2 formula": Fp}
    if ytr.all() or (~ytr).all():
        for k in BASELINES:
            preds[k] = np.full(len(Ft), 1.0 if ytr.all() else -1.0)
    else:
        preds["majority"] = np.full(len(Ft), 1.0 if ytr.mean() > 0.5 else -1.0)
        lr = make_pipeline(StandardScaler(), LogisticRegression(C=1e6, max_iter=20000)).fit(Xb[fit], ytr)
        preds["logistic(x1,x2): one line"] = lr.decision_function(Xb)
        Fc = np.full(len(Ft), np.inf)
        for name in ("y_D", "y_hi", "y_lo"):
            y = tg[name].values
            use = fit & np.isfinite(y)
            if use.sum() == 0:
                continue
            if not L.is_active(y[use]):
                if np.median(y[use]) < 0:
                    Fc = np.minimum(Fc, -1.0)
                continue
            cq = make_pipeline(PolynomialFeatures(2, include_bias=False), StandardScaler(),
                               LogisticRegression(C=1e6, max_iter=20000)).fit(Xb[use], y[use] > 0)
            d = cq.decision_function(Xb)
            Fc = np.minimum(Fc, d / np.std(d))
        preds["conic per edge (logistic, quadratic features)"] = np.where(np.isfinite(Fc), Fc, 1.0)
        kn = make_pipeline(StandardScaler(), KNeighborsClassifier(5)).fit(Xb[fit], ytr)
        preds["5-NN(x1,x2)"] = kn.predict_proba(Xb)[:, 1] - 0.5
        gb = HistGradientBoostingClassifier(random_state=seed).fit(Xb[fit], ytr)
        preds["boosted trees (classifier)"] = gb.decision_function(Xb)
        s = np.median(np.abs(Ft[fit]))
        gr = HistGradientBoostingRegressor(random_state=seed).fit(Xb[fit], np.tanh(Ft[fit] / s))
        preds["boosted trees (margin regression)"] = gr.predict(Xb)
    rows = []
    for name, P in preds.items():
        for which in ("train", "valid", "test"):
            r = L.score_decision(m1, m2, Ft, P, blk, h1, h2, which)
            rows.append(dict(model=name, block=which, **r))
    return pd.DataFrame(rows)


def run(df: pd.DataFrame, tag: str, h1: float, h2: float, splits=SPLITS, variables=None, settings=None,
        workers=WORKERS, outdir=RES / "p2"):
    import runner as jobs
    outdir = pathlib.Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    plans, alljobs = {}, []
    for sp in splits:
        plans[sp], jb = prepare(df, sp, tag, outdir, h1, h2, variables, settings)
        alljobs += jb
    front_path = outdir / f"{tag}__fronts.jsonl"
    jobs.run(alljobs, front_path, workers=workers)
    fronts = {r["id"]: r for r in jobs.read(front_path)}
    summary = {}
    for sp in splits:
        formula, tables, F, block = finish(df, plans[sp], fronts, h1, h2)
        L.dump(formula, outdir / f"{tag}__{sp}__formula.json")
        for name, t in tables.items():
            t.to_csv(outdir / f"{tag}__{sp}__{name}__front.csv", index=False)
        sc = score_all(df, F, block, h1, h2)
        sc.to_csv(outdir / f"{tag}__{sp}__scores.csv", index=False)
        pd.DataFrame(dict(m1=df.m1, m2=df.m2, block=block, F_pred=F)).to_csv(outdir / f"{tag}__{sp}__decision.csv", index=False)
        summary[sp] = dict(formula=formula, scores=sc)
        print(f"\n=== {tag} split {sp}: total size {formula['total_size']} nodes, "
              f"{formula['total_constants']} constants, {formula['n_loss_evaluations']:,} loss evaluations")
        for name, p in formula["parts"].items():
            if p["active"]:
                print(f"  {name}: from the search with scale {p['scale_rule']} = {p['scale']:.6g}; size {p['size']}; f = {p['equation']}")
            else:
                print(f"  {name}: not fitted (constant sign {p['constant_sign']:+d} on the training block)")
        cols = ["model", "block", "balanced_accuracy", "tp", "tn", "fp", "fn", "n_true_test", "fwd_median", "fwd_p95", "fwd_max", "rev_median", "rev_p95", "rev_max"]
        print(sc[sc.block == "test"][cols].to_string(index=False, float_format=lambda x: f"{x:.4f}"))
    return summary


def lagrange_table(n1=200, n2=40, h1=0.4, h2=0.05) -> pd.DataFrame:
    """Circular Lagrange orbits on a mass grid, m3 = 1. Non-trivial exponents from
    s^4 + w^2 s^2 + (beta/4) w^4 = 0 (logbook, experiment 002); indices rho = 2 cosh(2 pi s / w)."""
    m1, m2 = np.meshgrid(h1 * np.arange(1, n1 + 1), h2 * np.arange(1, n2 + 1), indexing="ij")
    m1, m2 = m1.ravel(), m2.ravel()
    beta = 27 * (m1 * m2 + m1 + m2) / (m1 + m2 + 1) ** 2
    root = np.sqrt((1 - beta).astype(complex))
    r1 = 2 * np.cosh(2 * np.pi * np.sqrt((-1 + root) / 2))
    r2 = 2 * np.cosh(2 * np.pi * np.sqrt((-1 - root) / 2))
    a, b = (r1 + r2).real, (r1 * r2).real + 2
    return pd.DataFrame(dict(m1=m1, m2=m2, m3=1.0, a=a, b=b, beta=beta))


def main(argv):
    mode = argv[1] if len(argv) > 1 else "dev"
    if mode == "dev":
        sys.path.insert(0, str(HERE))
        from common import load_table
        df = load_table()
        run(df, "dev_roadmap_case2", 0.1, 0.1, splits=SPLITS + ("S1",))     # S1: extra split of the development study
    elif mode == "lagrange":
        run(lagrange_table(), "lagrange", 0.4, 0.05)
    elif mode == "table":
        df = pd.read_csv(argv[2])
        run(df, argv[3], float(argv[4]), float(argv[5]))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv)
