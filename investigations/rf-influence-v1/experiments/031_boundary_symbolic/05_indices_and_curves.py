"""Step 5: symbolic regression, plain squared error, for quantities other than P2's targets, on
split S1 of the development family (same grammar, cap, search effort and selection rule as P2):

  a, b            reduced characteristic coefficients  -> verdict from sign(margin(a_hat, b_hat))
  margin          the signed margin itself             -> verdict from its sign
  y_hi, y_lo      2 - rho_hi, 2 + rho_lo (unsaturated) -> verdict from both signs
  curve_T, curve_PD   the boundary pieces as curves x1 = h(x2), fitted to the crossing points of
                  g_hi (tangent piece) and g_lo (period-doubling piece) in the train blocks;
                  verdict: x1 > max(h_T, h_PD)

    .env/bin/python experiments/031_boundary_symbolic/05_indices_and_curves.py

Outputs: results/031_boundary_symbolic/l2/ (fronts, per-target front tables),
l2_summary.csv (fit quality per target), l2_scores.csv (verdict and boundary scores).
"""
from common import *  # noqa: F401,F403
import p2lib as L
import p2_procedure as P
import runner

H = 0.1
SPLIT = "S1"


def margin_ab(a, b):
    return P.true_margin(a, b)


def main():
    out = RES / "l2"
    out.mkdir(exist_ok=True)
    df = load_table()
    X = L.features(df.m1, df.m2, df.m3)
    blk = L.split(SPLIT, df.m1.values, df.m2.values)
    cells = L.se_cells(df.m1.values, df.m2.values)
    tg = L.targets(df.a, df.b)
    Ft = P.true_margin(df.a.values, df.b.values)
    Y = dict(a=df.a.values, b=df.b.values, margin=Ft, y_hi=tg.y_hi.values, y_lo=tg.y_lo.values)
    rng = np.random.default_rng(L.FROZEN["seed"])
    idx = np.flatnonzero(blk == "train")
    idx = np.sort(rng.choice(idx, L.FROZEN["n_search"], replace=False))
    jobs = []
    for name, y in Y.items():
        npz = out / f"dev__{SPLIT}__{name}.npz"
        np.savez(npz, X=X.values[idx], names=np.array(list(X.columns)), y=y[idx])
        jobs.append(dict(id=f"l2|{SPLIT}|{name}", npz=str(npz), kind="l2"))
    # boundary curves
    bp = pd.read_csv(RES / "boundary_points.csv")
    key = {(int(round(a * 10)), int(round(b * 10))): k for a, b, k in zip(df.m1, df.m2, blk)}
    bp["block"] = [key.get((int(round(a * 10)), int(round(b * 10))), "none") for a, b in zip(bp.m1, bp.m2)]
    bp["cell"] = L.se_cells(np.r_[bp.m1.values, df.m1.min(), df.m1.max()], np.r_[bp.m2.values, df.m2.min(), df.m2.max()])[:-2]
    for piece in ("T", "PD"):
        q = bp[(bp.piece == piece) & (bp.block == "train")]
        npz = out / f"dev__{SPLIT}__curve_{piece}.npz"
        np.savez(npz, X=q[["m2"]].values, names=np.array(["x2"]), y=q.m1.values)
        jobs.append(dict(id=f"l2|{SPLIT}|curve_{piece}", npz=str(npz), kind="l2"))
    fp = out / "fronts.jsonl"
    runner.run(jobs, fp, workers=4)
    fronts = {r["id"]: r for r in runner.read(fp)}

    chosen, rows = {}, []
    for name, y in Y.items():
        va, te, tr = blk == "valid", blk == "test", blk == "train"
        c, t = L.select_one_se(fronts[f"l2|{SPLIT}|{name}"]["front"], X[va], y[va], cells[va], "l2", "loss")
        t.to_csv(out / f"dev__{SPLIT}__{name}__front.csv", index=False)
        pred = L.evaluate(c["equation"], X)
        chosen[name] = pred
        fvu = lambda m: float(np.mean((pred[m] - y[m]) ** 2) / np.var(y[m]))  # noqa: E731
        rows.append(dict(target=name, size=int(c["size"]), constants=L.n_constants(c["equation"]),
                         rms_train=float(np.sqrt(np.mean((pred[tr] - y[tr]) ** 2))), fvu_train=fvu(tr), fvu_valid=fvu(va), fvu_test=fvu(te),
                         rms_test=float(np.sqrt(np.mean((pred[te] - y[te]) ** 2))),
                         evals=fronts[f"l2|{SPLIT}|{name}"]["n_loss_evaluations"], equation=c["equation"]))
    for piece in ("T", "PD"):
        q = bp[bp.piece == piece]
        Xq = pd.DataFrame(dict(x2=q.m2.values))
        va = (q.block == "valid").values
        tr = (q.block == "train").values
        te = (q.block == "test").values
        c, t = L.select_one_se(fronts[f"l2|{SPLIT}|curve_{piece}"]["front"], Xq[va], q.m1.values[va], q.cell.values[va], "l2", "loss")
        t.to_csv(out / f"dev__{SPLIT}__curve_{piece}__front.csv", index=False)
        pq = L.evaluate(c["equation"], Xq)
        chosen[f"curve_{piece}"] = L.evaluate(c["equation"], pd.DataFrame(dict(x2=df.m2.values)))
        rms = lambda m: float(np.sqrt(np.mean((pq[m] - q.m1.values[m]) ** 2))) if m.any() else float("nan")  # noqa: E731
        rows.append(dict(target=f"curve_{piece} (x1 = h(x2); rms in mass units)", size=int(c["size"]), constants=L.n_constants(c["equation"]),
                         rms_train=rms(tr), rms_test=rms(te), evals=fronts[f"l2|{SPLIT}|curve_{piece}"]["n_loss_evaluations"],
                         equation=c["equation"]))
    summ = pd.DataFrame(rows)
    summ.to_csv(RES / "l2_summary.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 160)
    print(summ.to_string(float_format=lambda x: f"{x:.4g}"))

    dec = {
        "SR (a, b) -> margin": margin_ab(chosen["a"], chosen["b"]),
        "SR margin": chosen["margin"],
        "SR y_hi, y_lo (plain L2)": np.minimum(chosen["y_hi"] / np.nanstd(Y["y_hi"]), chosen["y_lo"] / np.nanstd(Y["y_lo"])),
        "SR curves x1 = h(x2)": df.m1.values - np.maximum(chosen["curve_T"], chosen["curve_PD"]),
    }
    srows = []
    for name, F in dec.items():
        for w in ("train", "valid", "test"):
            srows.append(dict(model=name, block=w, **L.score_decision(df.m1.values, df.m2.values, Ft, F, blk, H, H, w)))
    sc = pd.DataFrame(srows)
    sc.to_csv(RES / "l2_scores.csv", index=False)
    cols = ["model", "block", "balanced_accuracy", "fp", "fn", "n_true_test", "fwd_median", "fwd_p95", "fwd_max", "rev_p95", "rev_max"]
    print(sc[cols].to_string(index=False, float_format=lambda x: f"{x:.3f}"))
    print("total loss evaluations:", sum(r["n_loss_evaluations"] for r in fronts.values()))


if __name__ == "__main__":
    main()
