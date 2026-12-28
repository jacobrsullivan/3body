"""Step 7: (A) self-test of the frozen function p1_procedure.py, end to end on the development
family; (B) P1 on a second family whose coefficients are known in closed form: the circular
Lagrange triangle, whose boundary (Routh, beta = 1) is a collision of the two indices, a kind of
boundary that the development family does not contain.

Run:  .env/bin/python experiments/030_boundary_surrogate/s07_selftest_lagrange.py   (about 2 minutes, 1 process)
Outputs: results/030_boundary_surrogate/selftest.json, lagrange.json;
         experiments/030_boundary_surrogate/fig_lagrange.png

Closed form used in (B) (logbook entry 1, experiment 002: the non-trivial exponents s of the
circular Lagrange orbit satisfy s^4 + w^2 s^2 + (beta / 4) w^4 = 0, w the rotation rate,
beta = 27 (m1 m2 + m2 m3 + m3 m1) / M^2). Over one period 2 pi / w the multipliers are
exp(2 pi s / w), so with z = (-1 +- sqrt(1 - beta)) / 2 the indices are rho = 2 cosh(2 pi sqrt(z)),
and a = rho_1 + rho_2, b = rho_1 rho_2 + 2. Both are real-analytic in beta through beta = 1.
"""
import hashlib
import json
import pathlib
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "src"))
import bs_lib as L  # noqa: E402
import bs_run as R  # noqa: E402
import p1_procedure as P1  # noqa: E402
from rfi import catalog, labels  # noqa: E402


def lagrange_ab(m1, m2, m3):
    M = m1 + m2 + m3
    beta = 27.0 * (m1 * m2 + m2 * m3 + m3 * m1) / M ** 2
    sq = np.sqrt((1.0 - beta).astype(complex))
    r1 = 2.0 * np.cosh(2.0 * np.pi * np.sqrt((-1.0 + sq) / 2.0))
    r2 = 2.0 * np.cosh(2.0 * np.pi * np.sqrt((-1.0 - sq) / 2.0))
    return (r1 + r2).real, (r1 * r2).real + 2.0, beta


def part_a():
    out = {}
    recs = catalog.load("liliao_large", "roadmap_case2")          # development tier
    assert catalog.tier("liliao_large", "roadmap_case2") == "dev"
    ids = [r["id"] for r in recs]
    M = np.array([r["masses"] for r in recs], float)
    lab = {}
    with open(ROOT / "results" / "labels_rung0" / "liliao_large__roadmap_case2.jsonl") as fh:
        for line in fh:
            d = json.loads(line)
            lab[d["id"]] = d
    calls = []

    def labeller(i):
        calls.append(i)
        return P1.from_rfi_label(lab[ids[i]])
    truth = np.array([lab[i]["verdict"] == "stable" for i in ids])
    res = {}
    for n in (30, 100, 300, 1000):
        calls.clear()
        r = P1.run(M, labeller, n=n)
        test = ~r["is_anchor"]
        c = L.confusion(truth[test], r["stable"][test])
        res[n] = {"labeller_calls": len(calls), "skipped": len(r["skipped"]), "bal_acc": c["bal_acc"],
                  "TP": c["TP"], "FN": c["FN"], "FP": c["FP"], "TN": c["TN"], "diagnostics": r["diagnostics"]}
        if n == 1000:
            r1000 = r
        if n == 300:
            r300 = r
    out["end_to_end_dev"] = res
    # against scipy's implementation of the same interpolant
    from scipy.interpolate import RBFInterpolator
    x, _ = P1.variables(M)
    anc = r1000["anchors"]
    ab = r1000["model"]["anchor_ab"]
    ref = RBFInterpolator(x[anc], ab, kernel="quintic", degree=2)(x[::7])
    out["max_abs_diff_vs_scipy_RBFInterpolator"] = float(np.abs(ref - np.column_stack([r1000["a_hat"], r1000["b_hat"]])[::7]).max())
    # row order must not matter
    perm = np.random.default_rng(0).permutation(len(M))
    o1 = P1.anchor_order(M, 300)
    o2 = perm[P1.anchor_order(M[perm], 300)]
    out["anchor_order_invariant_under_row_permutation"] = bool(np.array_equal(o1, o2))
    # only mass ratios matter
    o3 = P1.anchor_order(M * 3.7, 300)
    out["anchor_order_invariant_under_mass_rescaling"] = bool(np.array_equal(o1, o3))
    m3 = P1.fit(M * 3.7, anc, ab[:, 0], ab[:, 1])
    out["max_abs_diff_prediction_under_mass_rescaling"] = float(np.abs(P1.predict(m3, M * 3.7)["a_hat"] - r1000["a_hat"]).max())
    # interpolation residual at the anchors
    out["max_abs_residual_at_anchors"] = float(np.abs(np.column_stack([r1000["a_hat"], r1000["b_hat"]])[anc] - ab).max())
    # leave-one-out residuals (Rippa's formula) against brute-force refits, n = 300
    a300, lab300 = r300["anchors"], r300["model"]["anchor_ab"]
    worst, scale = 0.0, 0.0
    for k in range(0, 300, 25):
        keep = np.delete(np.arange(300), k)
        mk = P1.fit(M, a300[keep], lab300[keep, 0], lab300[keep, 1])
        pk = P1.predict(mk, M[a300[k]:a300[k] + 1])
        brute = lab300[k] - np.array([pk["a_hat"][0], pk["b_hat"][0]])
        worst = max(worst, float(np.abs(brute - r300["model"]["loo"][k]).max()))
        scale = max(scale, float(np.abs(brute).max()))
    out["loo_formula_vs_brute_force"] = {"anchors_checked": 12, "max_abs_diff": worst, "largest_residual_checked": scale}
    # usable-anchor rule
    out["usable_rule_examples"] = {
        "none": P1.usable(None), "nan": P1.usable({"coeffs": [float("nan"), 1.0]}),
        "bad_closure": P1.usable({"coeffs": [1.0, 1.0], "closure": 1e-3}),
        "runs_disagree": P1.usable({"coeffs": [1.0, 1.0], "coeffs_prev": [1.001, 1.0], "closure": 1e-12}),
        "good": P1.usable({"coeffs": [1.0, 1.0], "coeffs_prev": [1.0 + 1e-9, 1.0], "closure": 1e-12})}
    for f in ("p1_procedure.py", "p1_definition.json"):
        out["sha256_" + f] = hashlib.sha256((HERE / f).read_bytes()).hexdigest()
    return out


def part_b():
    out = {}
    # closed form against Labeller A on the five circular Lagrange benchmarks
    chk = []
    for r in catalog.load("benchmarks"):
        if r["id"].startswith("bench-lagrange-e0-"):
            lab = labels.label_record(r, max_rung=0)
            m = np.array(r["masses"], float)
            a, b, beta = lagrange_ab(m[0:1], m[1:2], m[2:3])
            chk.append({"id": r["id"], "beta": float(beta[0]), "a_formula": float(a[0]), "b_formula": float(b[0]),
                        "a_labeller": lab["runs"][-1]["coeffs"][0], "b_labeller": lab["runs"][-1]["coeffs"][1],
                        "verdict_labeller": lab["verdict"], "margin_formula": float(P1.margin(a, b)[0])})
    out["closed_form_vs_labeller"] = chk
    # synthetic family: m3 = 1, m1 and m2 on a 60 x 60 grid of step 0.001
    h = 0.001
    g1, g2 = np.meshgrid(np.arange(1, 61) * h, np.arange(1, 61) * h, indexing="ij")
    m1, m2 = g1.ravel(), g2.ravel()
    m3 = np.ones_like(m1)
    a, b, beta = lagrange_ab(m1, m2, m3)
    mg = P1.margin(a, b)
    st = mg > 0
    M = np.column_stack([m1, m2, m3])
    disc = a * a - 4 * (b - 2)
    t = {"m1": m1, "m2": m2, "m3": m3, "a": a, "b": b, "margin": mg, "stable": st,
         "rho_hi": np.where(disc >= 0, (a + np.sqrt(np.abs(disc))) / 2, a / 2),
         "rho_lo": np.where(disc >= 0, (a - np.sqrt(np.abs(disc))) / 2, a / 2)}
    grid = L.Grid(m1, m2, h=h)
    R._T["t"], R._T["grid"] = t, grid                      # make bs_run score this family
    out["family"] = {"n": int(len(m1)), "stable": int(st.sum()), "boundary_edges": int(len(grid.boundary(st))),
                     "beta_range": [float(beta.min()), float(beta.max())],
                     "stable_with_beta_above_1": int((st & (beta > 1)).sum()), "unstable_with_beta_below_1": int((~st & (beta < 1)).sum())}
    order = P1.anchor_order(M, 300)
    x, _ = P1.variables(M)
    res = []
    keep = {}
    for n in (10, 20, 30, 50, 100, 300):
        anc = order[:n]
        test = np.setdiff1d(np.arange(len(M)), anc)
        pr = P1.predict(P1.fit(M, anc, a[anc], b[anc]), M)
        keep[n] = (anc, pr["stable"])
        row = {"n": n, "anchors_stable": int(st[anc].sum())}
        sc = L.score(t, grid, pr["stable"], test)
        row["P1"] = {"bal_acc": sc["bal_acc"], "wrong": sc["FN"] + sc["FP"], "FN": sc["FN"], "FP": sc["FP"],
                     "boundary_sym_mean": sc["boundary"]["sym_mean"], "boundary_t2p_max": sc["boundary"]["t2p_max"],
                     "strata_wrong": [s["FN"] + s["FP"] for s in sc["strata"]], "strata_n": [s["n"] for s in sc["strata"]]}
        if n >= 20:
            pc = P1.p1c_fit_predict  # polynomial variants on the same anchors
            for d in (2, 4, 6):
                if (d + 1) * (d + 2) <= n:
                    old = P1.P1C_DEGREE
                    P1.P1C_DEGREE = d
                    pp = pc(M, anc, a[anc], b[anc], M)
                    P1.P1C_DEGREE = old
                    c = L.confusion(st[test], pp["stable"][test])
                    row[f"poly{d}_ab"] = {"bal_acc": c["bal_acc"], "wrong": c["FN"] + c["FP"]}
        tests = {"all": test}
        # the same spline surrogate of (a, b) in the mass ratios themselves instead of their logs
        xm = L.Normaliser("m_iso", m1, m2)(m1, m2)
        ancm = L.fps_order(xm, n)
        testm = np.setdiff1d(np.arange(len(M)), ancm)
        Pm = L.PHSModel("quintic").fit(xm[ancm], np.column_stack([a[ancm], b[ancm]])).predict(xm)
        c = L.confusion(st[testm], (P1.margin(Pm[:, 0], Pm[:, 1]) > 0)[testm])
        row["spline_ab_mass_ratio_variables"] = {"bal_acc": c["bal_acc"], "wrong": c["FN"] + c["FP"]}
        for r in R.surrogate_rows(x, anc, tests, specs=[("rbf", "quintic")], targets=("rho", "label")):
            s = r["scores"]["all"]
            row["spline_" + r["target"]] = {"bal_acc": s["bal_acc"], "wrong": s["FN"] + s["FP"]}
        best = None
        for r in R.baseline_rows(x, anc, tests):
            s = r["scores"]["all"]
            row[r["model"][0]] = {"bal_acc": s["bal_acc"], "wrong": s["FN"] + s["FP"]}
            if r["model"][0] != "knn1" and (best is None or s["bal_acc"] > best[0]):
                best = (s["bal_acc"], r["model"][0], s["FN"] + s["FP"])
        row["best_sklearn_baseline"] = {"bal_acc": best[0], "which": best[1], "wrong": best[2]}
        res.append(row)
    out["scores"] = res

    fig, ax = plt.subplots(1, 3, figsize=(16, 5))
    s0 = ax[0].scatter(m2, m1, c=np.sign(mg) * np.log10(1 + np.abs(mg) / 1e-3), s=9, marker="s", cmap="RdBu", vmin=-4, vmax=4)
    plt.colorbar(s0, ax=ax[0])
    ax[0].set_title("circular Lagrange family, exact signed margin\n(sign x log10(1 + |margin| / 1e-3))")
    Bt = grid.boundary(st)
    for a_, n in zip(ax[1:], (30, 100)):
        anc, pred = keep[n]
        wrong = pred != st
        wrong[anc] = False
        a_.scatter(m2, m1, c=np.where(st, "#cfe0f5", "#f3d9c9"), s=9, marker="s")
        a_.plot(Bt[:, 1], Bt[:, 0], "k.", ms=2, label="exact boundary (grid edges)")
        Bp = grid.boundary(pred)
        a_.plot(Bp[:, 1], Bp[:, 0], ".", color="C2", ms=1.5, label="P1 boundary")
        a_.plot(m2[anc], m1[anc], "+", color="0.3", ms=4, label="anchors")
        a_.plot(m2[wrong], m1[wrong], "rx", ms=4, label=f"wrong ({int(wrong.sum())})")
        a_.set_title(f"P1, n = {n}")
        a_.legend(fontsize=7)
    for a_ in ax:
        a_.set_xlabel("m2")
        a_.set_ylabel("m1")
    plt.tight_layout()
    plt.savefig(HERE / "fig_lagrange.png", dpi=110)
    plt.close()
    return out


if __name__ == "__main__":
    A = part_a()
    (L.RES / "selftest.json").write_text(json.dumps(A, indent=1))
    print(json.dumps(A, indent=1))
    B = part_b()
    (L.RES / "lagrange.json").write_text(json.dumps(B, indent=1))
    print(json.dumps(B["closed_form_vs_labeller"], indent=1))
    print(json.dumps(B["family"]))
    for r in B["scores"]:
        print(r["n"], r["anchors_stable"], {k: (round(v["bal_acc"], 4), v["wrong"]) for k, v in r.items() if isinstance(v, dict)})
