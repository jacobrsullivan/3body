"""Step 4: closed forms written by hand, and the baselines, on the development family.

Sizes: a line x1 + c x2 - K has 5 nodes and 2 constants; a conic written as
x1 (a x1 + b x2 + d) + x2 (c x2 + e) + f has 21 nodes and 5 free constants (6 written, one is a
scale); a cubic 47 nodes and 9 free constants. "Two" means one per index edge (y_hi and y_lo).

Hand forms (each fitted on train + valid blocks only, scored on the test block of the same split):
  H1  one line:        linearly stable <=> x1 + c x2 > K                      (logistic regression on x1, x2)
  H2  two lines:       linearly stable <=> both  x1 + c_k x2 > K_k            (one line per index edge,
                       logistic regression on the sign of y_hi and of y_lo)
  H3  two conics:      as H2 with full quadratics in x1, x2
  H4  two cubics:      as H2 with full cubics in x1, x2
  H2L, H3L             as H2, H3 in log x1, log x2
  H5  two motifs:      linearly stable <=> x1 > c1 mu3 and x1 > c2 sigma2   (10 nodes, 2 constants). These
                       two 5-node forms recur on the Pareto fronts of the P2 searches (tangent
                       edge: x1 - c1 mu3; period-doubling edge: x1 - c2 sigma2). Written down after
                       seeing those fronts on every split, so H5 is post hoc. c1, c2 minimise the
                       share of wrong signs of y_hi, y_lo on train + valid (grid search).
  C1..C3               boundary as a curve x1 = h(x2) per piece (tangent piece T: rho_hi = +2;
                       period-doubling piece PD: rho_lo = -2), h a polynomial of degree 1..3 fitted
                       by least squares to the crossing points that lie in train + valid blocks;
                       linearly stable <=> x1 > max(h_T(x2), h_PD(x2))
Baselines: majority, 5-NN, boosted trees (classifier; regression of the margin).

Outputs: results/031_boundary_symbolic/hand_forms_scores.csv, hand_forms_constants.json;
figure fig04_hand_forms.png
"""
from common import *  # noqa: F401,F403
import itertools
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

import p2lib as L
import p2_procedure as P

H = 0.1
SPLITS = ("S8", "S1", "S2", "S2r")


def poly_logit(deg, log=False):
    return make_pipeline(PolynomialFeatures(deg, include_bias=False), StandardScaler(),
                         LogisticRegression(C=1e6, max_iter=20000))


def explicit_coeffs(model, deg):
    """Coefficients of the decision polynomial in the raw variables (monomial order of sklearn)."""
    pf, sc, lr = model.steps[0][1], model.steps[1][1], model.steps[2][1]
    w = lr.coef_[0] / sc.scale_
    c0 = lr.intercept_[0] - float(np.sum(lr.coef_[0] * sc.mean_ / sc.scale_))
    names = pf.get_feature_names_out(["u", "v"])
    return dict(const=c0, **{n: float(x) for n, x in zip(names, w)})


def main():
    df = load_table()
    tg = L.targets(df.a, df.b)
    Ft = P.true_margin(df.a.values, df.b.values)
    X = np.column_stack([df.m1.values, df.m2.values])
    Xl = np.log(X)
    bp = pd.read_csv(RES / "boundary_points.csv")
    rows, consts, decisions = [], {}, {}
    for sp in SPLITS:
        blk = L.split(sp, df.m1.values, df.m2.values)
        fit = blk != "test"
        bblk = None
        preds = {}
        # H1
        m = poly_logit(1).fit(X[fit], Ft[fit] > 0)
        preds["H1 one line (logistic)"] = (m.decision_function(X), 5, 2)
        c = explicit_coeffs(m, 1)
        consts[f"{sp}|H1"] = dict(c=c["v"] / c["u"], K=-c["const"] / c["u"])
        for tagname, deg, feats, size in (("H2 two lines", 1, X, (10, 4)), ("H3 two conics", 2, X, (42, 10)), ("H4 two cubics", 3, X, (94, 18)),
                                          ("H2L two lines in logs", 1, Xl, (14, 4)), ("H3L two conics in logs", 2, Xl, (50, 10))):
            Fp = np.full(len(df), np.inf)
            for name in ("y_hi", "y_lo"):
                y = tg[name].values
                if (y[fit] > 0).all() or (y[fit] < 0).all():
                    continue
                mm = poly_logit(deg).fit(feats[fit], y[fit] > 0)
                d = mm.decision_function(feats)
                Fp = np.minimum(Fp, d / np.std(d))
                cc = explicit_coeffs(mm, deg)
                if deg == 1:
                    consts[f"{sp}|{tagname}|{name}"] = dict(c=cc["v"] / cc["u"], K=-cc["const"] / cc["u"])
                else:
                    consts[f"{sp}|{tagname}|{name}"] = cc
            preds[tagname] = (Fp, *size)
        # H5: the two recurring 5-node motifs of the searches
        M_ = df.m1.values + df.m2.values + df.m3.values
        feats5 = {"y_hi": df.m3.values / M_, "y_lo": (df.m1.values * df.m2.values + df.m2.values * df.m3.values + df.m3.values * df.m1.values) / M_**2}
        Fp = np.full(len(df), np.inf)
        for name, grid in (("y_hi", np.arange(80, 200, 0.05)), ("y_lo", np.arange(15, 45, 0.01))):
            y = tg[name].values
            if (y[fit] > 0).all() or (y[fit] < 0).all():
                continue
            ratio = (df.m1.values / feats5[name])[fit]              # f > 0 <=> x1 / feature > c
            pos = np.sort(ratio[y[fit] > 0]); neg = np.sort(ratio[y[fit] < 0])
            err = (np.searchsorted(pos, grid, side="right") + (len(neg) - np.searchsorted(neg, grid, side="right"))) / fit.sum()
            c = float(grid[np.argmin(err)])
            consts[f"{sp}|H5|{name}"] = dict(c=c, wrong_sign_share_fit=float(err.min()))
            d = df.m1.values - c * feats5[name]
            Fp = np.minimum(Fp, d / np.std(d))
        preds["H5 two motifs: x1 > c1 mu3, x1 > c2 sigma2"] = (Fp, 10, 2)
        # curves x1 = h(x2) per piece from crossing points in train + valid blocks
        bb = bp[bp["index"].isin(["g_hi", "g_lo"]) & (bp.piece != "T_left")].copy()
        # block of a crossing point: block of the nearest grid point
        key = {(int(round(a * 10)), int(round(b * 10))): k for a, b, k in zip(df.m1, df.m2, blk)}
        bb["block"] = [key.get((int(round(a * 10)), int(round(b * 10))), "none") for a, b in zip(bb.m1, bb.m2)]
        for deg in (1, 2, 3):
            hs = []
            for piece in ("T", "PD"):
                q = bb[(bb.piece == piece) & (bb.block.isin(["train", "valid"]))]
                if len(q) < deg + 2:
                    continue
                co = np.polyfit(q.m2, q.m1, deg)
                hs.append(np.polyval(co, df.m2.values))
                consts[f"{sp}|C{deg}|{piece}"] = dict(coeffs_high_to_low=[float(x) for x in co], n_points=int(len(q)))
            if hs:
                preds[f"C{deg} curves x1 = h(x2), degree {deg}"] = (df.m1.values - np.max(hs, axis=0), 2 * (4 * deg + 1) + 3, 2 * (deg + 1))
        sc = P.score_all(df, np.zeros(len(df)), blk, H, H)
        sc = sc[sc.model.isin(["majority", "5-NN(x1,x2)", "boosted trees (classifier)", "boosted trees (margin regression)"])]
        rows.append(sc.assign(split=sp, size=np.nan, constants=np.nan))
        for name, (Fp, size, nc) in preds.items():
            decisions[(sp, name)] = Fp
            for w in ("train", "valid", "test"):
                r = L.score_decision(df.m1.values, df.m2.values, Ft, Fp, blk, H, H, w)
                rows.append(pd.DataFrame([dict(model=name, block=w, split=sp, size=size, constants=nc, **r)]))
    t = pd.concat(rows, ignore_index=True)
    t.to_csv(RES / "hand_forms_scores.csv", index=False)
    L.dump(consts, RES / "hand_forms_constants.json")
    pd.set_option("display.width", 250)
    cols = ["split", "model", "size", "constants", "balanced_accuracy", "fp", "fn", "n_true_test", "fwd_median", "fwd_p95", "fwd_max", "rev_p95", "rev_max"]
    print(t[t.block == "test"][cols].to_string(index=False, float_format=lambda x: f"{x:.3f}"))
    for k, v in consts.items():
        if "H1" in k or "H2 " in k or "H5" in k:
            print(k, v)
    # figure
    fig, ax = plt.subplots(1, 4, figsize=(24, 6))
    act = bp[bp.active]
    for a_, sp in zip(ax, SPLITS):
        blk = L.split(sp, df.m1.values, df.m2.values)
        colour = {"train": "#dddddd", "valid": "#b8d4ee", "test": "#f6d2a9"}
        a_.scatter(df.m1, df.m2, c=[colour[b] for b in blk], s=1.5, marker="s")
        a_.plot(act.m1, act.m2, "k.", ms=2, label="boundary (labeller A)")
        for name, col in (("H1 one line (logistic)", "tab:red"), ("H5 two motifs: x1 > c1 mu3, x1 > c2 sigma2", "tab:green"), ("H3 two conics", "tab:purple")):
            cr = L.crossings(df.m1.values, df.m2.values, decisions[(sp, name)], H, H) * H
            a_.plot(cr[:, 0], cr[:, 1], ".", ms=1.5, color=col, label=name)
        a_.set_title(f"split {sp}: grey train, blue valid, orange test"); a_.set_xlabel("m1"); a_.set_ylabel("m2"); a_.legend(fontsize=8)
        a_.set_xlim(0, 14)
    fig.tight_layout(); fig.savefig(FIG / "fig04_hand_forms.png", dpi=100)


if __name__ == "__main__":
    main()
