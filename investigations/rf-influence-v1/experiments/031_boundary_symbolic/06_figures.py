"""Step 6: figures and tables from the frozen-procedure runs (p2_procedure.py dev / lagrange).

Outputs: figures/fig06_p2_dev.png, fig06_p2_lagrange.png, fig06_fronts_dev.png;
results/031_boundary_symbolic/p2_summary.csv (one row per family, split, model, block),
p2_formulas.csv, search_ledger.csv (every search run in this experiment, with its count of loss
evaluations).
"""
from common import *  # noqa: F401,F403
import glob
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import p2lib as L
import p2_procedure as P

P2 = RES / "p2"
COL = {"train": "#e3e3e3", "valid": "#bcd6ee", "test": "#f8d9b4"}


def panel(a_, df, tag, sp, h1, h2, title_extra=""):
    blk = L.split(sp, df.m1.values, df.m2.values)
    dec = pd.read_csv(P2 / f"{tag}__{sp}__decision.csv")
    Ft = P.true_margin(df.a.values, df.b.values)
    a_.scatter(df.m1, df.m2, c=[COL[b] for b in blk], s=1.2, marker="s", rasterized=True)
    ct = L.crossings(df.m1.values, df.m2.values, Ft, h1, h2) * [h1, h2]
    cp = L.crossings(df.m1.values, df.m2.values, dec.F_pred.values, h1, h2) * [h1, h2]
    a_.plot(ct[:, 0], ct[:, 1], "k.", ms=2.5, label="boundary, labeller A")
    a_.plot(cp[:, 0], cp[:, 1], ".", color="tab:red", ms=1.8, label="boundary, P2 formula")
    sc = pd.read_csv(P2 / f"{tag}__{sp}__scores.csv")
    r = sc[(sc.model == "P2 formula") & (sc.block == "test")].iloc[0]
    f = json.loads((P2 / f"{tag}__{sp}__formula.json").read_text())
    a_.set_title(f"{sp}: {f['total_size']} nodes; test BA {r.balanced_accuracy:.3f}; boundary error median {r.fwd_median:.1f}, 95 % {r.fwd_p95:.1f} steps{title_extra}", fontsize=8)
    a_.set_xlabel("m1"); a_.set_ylabel("m2")


def main():
    dev = load_table()
    lag = P.lagrange_table()
    rows, frows = [], []
    for tag, df, h1, h2, xlim in (("dev_roadmap_case2", dev, .1, .1, (0, 15)), ("lagrange", lag, .4, .05, None)):
        fig, ax = plt.subplots(1, 5, figsize=(26, 5.6))
        for a_, sp in zip(ax, P.SPLITS):
            if not (P2 / f"{tag}__{sp}__decision.csv").exists():
                continue
            panel(a_, df, tag, sp, h1, h2)
            if xlim:
                a_.set_xlim(*xlim)
            sc = pd.read_csv(P2 / f"{tag}__{sp}__scores.csv")
            rows.append(sc.assign(family=tag, split=sp))
            f = json.loads((P2 / f"{tag}__{sp}__formula.json").read_text())
            for name, p in f["parts"].items():
                frows.append(dict(family=tag, split=sp, target=name, active=p["active"], scale=p.get("scale"), size=p.get("size"),
                                  constants=p.get("n_constants"), equation=p.get("equation"), constant_sign=p.get("constant_sign"),
                                  loss_evaluations=p.get("n_loss_evaluations"), seconds=p.get("seconds"), sha256=f["sha256"]))
        ax[0].legend(fontsize=8, loc="upper right")
        fig.suptitle(f"{tag}: grey = train blocks, blue = valid, orange = test", fontsize=10)
        fig.tight_layout(); fig.savefig(FIG / f"fig06_p2_{'dev' if tag.startswith('dev') else 'lagrange'}.png", dpi=95)
        plt.close(fig)
    if rows:
        pd.concat(rows, ignore_index=True).to_csv(RES / "p2_summary.csv", index=False)
        pd.DataFrame(frows).to_csv(RES / "p2_formulas.csv", index=False)
    # Pareto fronts, development family, split S1
    files = sorted(glob.glob(str(P2 / "dev_roadmap_case2__S1__y_*__front.csv")))
    if files:
        fig, ax = plt.subplots(1, len(files), figsize=(7 * len(files), 4.5), squeeze=False)
        for a_, fpath in zip(ax[0], files):
            t = pd.read_csv(fpath)
            a_.semilogy(t["size"], t.train_loss_full, "o-", color="0.5", label="train loss")
            a_.errorbar(t["size"], t.valid_loss, yerr=t.valid_loss_se, fmt="s-", color="tab:blue", label="valid loss (+- 1 SE over cells)")
            a_.semilogy(t["size"], np.maximum(t.valid_sign, 1e-4), "^--", color="tab:green", label="valid share of wrong signs")
            c = t[t.chosen_loss]
            a_.axvline(float(c["size"].iloc[0]), color="tab:red", lw=1, label="chosen (one-SE rule)")
            a_.set_xlabel("size (nodes)"); a_.set_title(fpath.split("__")[-2]); a_.legend(fontsize=8)
        fig.tight_layout(); fig.savefig(FIG / "fig06_fronts_dev.png", dpi=100)
    # ledger of every search
    led = []
    for fp in sorted(glob.glob(str(RES / "**" / "*fronts.jsonl"), recursive=True)):
        for line in open(fp):
            d = json.loads(line)
            led.append(dict(file=str(pathlib.Path(fp).relative_to(RES)), id=d["id"], loss=d["kind"], n_points=d["n_search_points"],
                            loss_evaluations=d["n_loss_evaluations"], seconds=round(d["seconds"], 1), front_members=len(d["front"])))
    led = pd.DataFrame(led)
    led.to_csv(RES / "search_ledger.csv", index=False)
    print(led.groupby("file").agg(searches=("id", "size"), loss_evaluations=("loss_evaluations", "sum"), seconds=("seconds", "sum")).to_string())
    print("all searches:", len(led), " loss evaluations:", f"{led.loss_evaluations.sum():,}")


if __name__ == "__main__":
    main()
