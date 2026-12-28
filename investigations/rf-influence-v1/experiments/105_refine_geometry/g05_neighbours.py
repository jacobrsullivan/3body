"""DEVELOPMENT, exploratory. Step 5: the geometry checked on single neighbours.

For every stored neighbour run of the share curves (results/104_dev_master/dev_neighbours.parquet,
rows with in_share_curve; sets opened, R2b, R3, R4, pilot2) with a stored level-set correction
below 0.05 (so that the first-order actions I1_hat, I2_hat mean something), and for every
distinct resonance line of order <= 4 (both sides; for a record that is several circuits of a
shorter orbit, the lines of the primitive orbit with their orders there, primitive.csv):
    s = (tau_hat^T k) . Ihat / d      s >= 1: the neighbour's initial actions lie beyond the line;
                                      0 < s < 1: it has gone the share s of the way (in action).
Tables (neighbours_check.md, neighbours_check.json):
  N1  share of regular-and-near neighbours (label v2, final horizon) by the number of lines beyond
  N2  the same by the lowest order among the lines beyond
  N3  isolated lines: neighbours for which every line outside one class has s < 0.1, by class
      (type single / joint / exch and order) and by s of that class
  N4  per-neighbour rules "lost when level >= 1": accuracy and area under the ROC curve (AUC) for
      level = largest s (first line), second-largest s (second line), the `frac` level
      (largest s / f_order), and the S2 reading (|I1_hat| + |I2_hat|) / S2
  N5  inside one rung of one orbit: on the rungs where between 20 % and 80 % of the neighbours are
      regular-and-near, the AUC of each level for telling the regular neighbours of that rung
      from the others (0.5: the single ray says nothing beyond the distance)
Run: .env/bin/python experiments/105_refine_geometry/g05_neighbours.py     (about 1 minute)
"""
import json
import time

import numpy as np
import pandas as pd
from scipy import stats

import g_cands as GC
import g_geom as GG
import g_lib as GL
from g_lib import M

SETS = ("opened", "R4", "pilot2", "R3", "R2b")
CLASSES = ["single1", "single2", "single3", "single4", "joint2", "joint3", "joint4", "exch2", "exch3", "exch4"]
BINS = [-np.inf, 0.1, 0.2, 0.3, 0.5, 0.7, 1.0, 1.5, 2.0, 3.0, 5.0, np.inf]
MAX_SHIFT = 0.05


def auc(score, y):
    """Area under the ROC curve of `score` for the event y = False (lost)."""
    y = np.asarray(y, dtype=bool)
    n1, n0 = int((~y).sum()), int(y.sum())
    if n1 == 0 or n0 == 0:
        return float("nan")
    r = stats.rankdata(score)
    return float((r[~y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def main():
    t0 = time.time()
    tuned = json.loads((GL.OUT / "tuned.json").read_text())
    F = GC.frac_table(tuned)
    O = pd.read_parquet(GL.MASTER / "dev_orbits.parquet")
    O = O.merge(pd.read_csv(GL.OUT / "primitive.csv")[["set", "orbit_id", "prim_mult", "m_1", "m_2"]],
                on=["set", "orbit_id"], how="left").set_index(["set", "orbit_id"])
    N = pd.read_parquet(GL.MASTER / "dev_neighbours.parquet")
    N = N[N["in_share_curve"] & N["set"].isin(SETS)]
    n_all = len(N)
    N = N[N["level_shift"] < MAX_SHIFT]
    banned = M.test_orbit_ids()
    parts = []
    for (s, oid), g in N.groupby(["set", "orbit_id"], sort=False):
        assert oid not in banned
        r = O.loc[(s, oid)]
        sg = (int(r["sigma_1"]), int(r["sigma_2"]))
        th = np.array([[r["tau_11"], r["tau_12"]], [r["tau_21"], r["tau_22"]]]) * r["U"]
        lines = GG.resonance_lines((r["omega_1"], r["omega_2"]), sg, th, 4, "both", int(r["prim_mult"]), (int(r["m_1"]), int(r["m_2"])))
        I = g[["I1_hat", "I2_hat"]].to_numpy()
        sk = GG.lam_table(I, lines)                     # here lam * rho^2 = s, because I already holds rho^2
        order = np.array([ln["order"] for ln in lines])
        cls = np.array([f"{ln['type']}{ln['order']}" for ln in lines])
        d = pd.DataFrame({"set": s, "orbit_id": oid, "rung": g["rung"].to_numpy(), "rho": g["rho"].to_numpy(),
                          "y": g["regnear_v2_final"].to_numpy().astype(bool)})
        d["n_beyond"] = (sk >= 1).sum(axis=1)
        d["min_order_beyond"] = np.where((sk >= 1).any(axis=1), np.where(sk >= 1, order[None, :], 99).min(axis=1), 0)
        d["lev_first"] = sk.max(axis=1)
        d["lev_second"] = GG.kth_largest(sk, 2)
        d["lev_frac"] = (sk / np.array([F[o] for o in order])[None, :]).max(axis=1)
        d["lev_S2"] = (np.abs(I).sum(axis=1)) / r["S2"]
        for c in CLASSES:
            m = cls == c
            d[c] = sk[:, m].max(axis=1) if m.any() else -np.inf
        parts.append(d)
    A = pd.concat(parts, ignore_index=True)
    out = {"rows_in_share_curves": int(n_all), "rows_with_level_shift_below_0.05": int(len(A)), "bins": [str(b) for b in BINS],
           "frac": {str(k): v for k, v in F.items()}}
    md = ["# Experiment 105: the geometry checked on single neighbours (DEVELOPMENT phase, exploratory)", "",
          f"Written by `experiments/105_refine_geometry/g05_neighbours.py`. {len(A)} of {n_all} stored neighbour runs "
          f"(level-set correction below {MAX_SHIFT}). \"Regular\" below means regular-and-near under label v2 at the final horizon. "
          "s = share of the way, in action, from the orbit to a resonance line along the neighbour's own ray; s >= 1: beyond the line.", ""]
    # N1, N2
    for key, col, title in (("N1", "n_beyond", "number of lines beyond"), ("N2", "min_order_beyond", "lowest order among the lines beyond (0: none)")):
        md += [f"## {key}. Share regular by the {title}", "", "| set | " + title + ": share regular / neighbours |", "|---|---|"]
        out[key] = {}
        for s in SETS:
            b = A[A["set"] == s]
            t = b.groupby(np.minimum(b[col], 6) if col == "n_beyond" else b[col])["y"].agg(["mean", "size"])
            out[key][s] = {str(int(k)): [float(v["mean"]), int(v["size"])] for k, v in t.iterrows()}
            lab = (lambda k: f"{int(k)}" + ("+" if col == "n_beyond" and k == 6 else ""))
            md.append(f"| {s} | " + "; ".join(f"{lab(k)}: {v['mean']:.3f} / {int(v['size'])}" for k, v in t.iterrows()) + " |")
        md.append("")
    # N3
    md += ["## N3. Isolated lines: share regular by class of line and s (every other class has s < 0.1)", "",
           "Cells: share regular / neighbours. Bins of s: " + ", ".join(f"({BINS[i]}, {BINS[i + 1]}]" for i in range(len(BINS) - 1)) + ".",
           "`single`: k1 = 0 or k2 = 0; `joint`: k1 k2 sigma_1 sigma_2 > 0; `exch`: < 0; the digit is the order. "
           "Classes with fewer than 8 neighbours at s > 0.1 are left out.", ""]
    out["N3"] = {}
    for s in SETS:
        b = A[A["set"] == s]
        md += [f"**{s}**", "", "| class | " + " | ".join(f"<= {BINS[i + 1]}" for i in range(len(BINS) - 1)) + " |", "|---|" + "---|" * (len(BINS) - 1)]
        out["N3"][s] = {}
        for c in CLASSES:
            others = [x for x in CLASSES if x != c]
            iso = b[b[others].max(axis=1) < 0.1]
            t = iso.groupby(pd.cut(iso[c], BINS), observed=False)["y"].agg(["mean", "size"])
            if t["size"].iloc[1:].sum() < 8:
                continue
            out["N3"][s][c] = [[None if n == 0 else float(m), int(n)] for m, n in zip(t["mean"], t["size"])]
            md.append(f"| {c} | " + " | ".join("" if n == 0 else f"{m:.2f} / {int(n)}" for m, n in zip(t["mean"], t["size"])) + " |")
        md.append("")
    # N4
    levs = ["lev_first", "lev_second", "lev_frac", "lev_S2"]
    md += ["## N4. Per-neighbour rule \"lost when level >= 1\": accuracy / AUC", "",
           "All neighbours of the set, and the neighbours of the rungs within half a decade of the orbit's measured rho_50 (\"near\").", "",
           "| set | neighbours | " + " | ".join(l[4:] for l in levs) + " | near: neighbours | " + " | ".join(l[4:] for l in levs) + " |",
           "|---|---|" + "---|" * (2 * len(levs) + 1)]
    out["N4"] = {}
    r50 = O["rho50_v2_final"]
    A["lr50"] = np.log10(r50.reindex(pd.MultiIndex.from_frame(A[["set", "orbit_id"]])).to_numpy())
    A["near"] = np.abs(np.log10(A["rho"]) - A["lr50"]) <= 0.5
    for s in SETS:
        b = A[A["set"] == s]
        bn = b[b["near"]]
        row, o = [s, str(len(b))], {}
        for sub, tag in ((b, "all"), (bn, "near")):
            if tag == "near":
                row.append(str(len(sub)))
            for l in levs:
                acc = float(((sub[l] < 1) == sub["y"]).mean())
                a = auc(sub[l].to_numpy(), sub["y"].to_numpy())
                o[f"{tag}_{l}"] = {"accuracy": acc, "auc": a, "n": int(len(sub))}
                row.append(f"{acc:.3f} / {a:.3f}")
        out["N4"][s] = o
        md.append("| " + " | ".join(row) + " |")
    md.append("")
    # N5
    md += ["## N5. Inside one rung of one orbit (rungs with 20 % to 80 % regular)", "",
           "Mean over (orbit, rung) cells of the AUC of each level for the lost neighbours of the cell; 0.5 means that, at a given "
           "distance, the single ray says nothing about which neighbours are lost. In brackets: 95 % bootstrap interval over cells "
           "(1,000 replicates, seed [20261228, 7]).", "",
           "| set | cells | neighbours | " + " | ".join(l[4:] for l in levs) + " |", "|---|---|---|" + "---|" * len(levs)]
    out["N5"] = {}
    rng = np.random.default_rng([GL.SEED, 7])
    for s in SETS:
        b = A[A["set"] == s]
        cells = []
        for _, g in b.groupby(["orbit_id", "rung"], sort=False):
            m = g["y"].mean()
            if len(g) >= 12 and 0.2 <= m <= 0.8:
                cells.append([auc(g[l].to_numpy(), g["y"].to_numpy()) for l in levs] + [len(g)])
        cells = np.array(cells) if cells else np.zeros((0, len(levs) + 1))
        row, o = [s, str(len(cells)), str(int(cells[:, -1].sum()) if len(cells) else 0)], {"cells": int(len(cells))}
        for j, l in enumerate(levs):
            if len(cells) >= 5:
                v = cells[:, j]
                bs = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(1000)]
                lo, hi = np.percentile(bs, [2.5, 97.5])
                o[l] = {"mean_auc": float(v.mean()), "ci": [float(lo), float(hi)]}
                row.append(f"{v.mean():.3f} [{lo:.3f}, {hi:.3f}]")
            else:
                row.append("too few cells")
        out["N5"][s] = o
        md.append("| " + " | ".join(row) + " |")
    md.append("")
    M.write_json(GL.OUT / "neighbours_check.json", out)
    (GL.OUT / "neighbours_check.md").write_text("\n".join(md))
    print("\n".join(md))
    print(round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
