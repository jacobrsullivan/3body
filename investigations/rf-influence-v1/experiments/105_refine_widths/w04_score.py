"""DEVELOPMENT, exploratory. Step 4: every candidate under the one scoring function w_lib.score.

Reads results/105_refine_widths/candidates.csv and results/104_dev_master/dev_orbits.parquet.
Writes results/105_refine_widths/scores.json and scores.md.

Run:  nice -n 5 .env/bin/python experiments/105_refine_widths/w04_score.py --boot 2000
"""
from __future__ import annotations

import argparse
import math
import time

import numpy as np
import pandas as pd

import w_lib as W

#: candidate column -> (group, description)
CANDS = [
    ("rho_S2", "reference", "rho_S2 as it stands (c = 1, kappa_exact)"),
    ("aLb", "reference", "a * L^b of experiment 101, a and b frozen from the opened family (2 tuned numbers)"),
    ("axis_le2", "axes", "S2 with lines of order 1 and 2 only"),
    ("axis_le3", "axes", "S2 with lines of order <= 3"),
    ("axis_single34", "axes", "S2 with orders 1, 2 and the single-mode lines of order 3, 4 (a both-mode line has zero width on an axis)"),
    ("ray_centre_all", "mean ray", "first centre of a line of order <= 4"),
    ("ray_inner_all", "mean ray", "inner border of the first zone (orders 3, 4); orders 1, 2 at the centre"),
    ("ray_inner_3", "mean ray", "the same, zones of order 3 only"),
    ("ray_inner_4", "mean ray", "the same, zones of order 4 only"),
    ("ray_outer_first", "mean ray", "outer border of the zone entered first"),
    ("ray_overlap", "mean ray", "first overlap of two zones; orders 1, 2 at the centre (the 'opposite idea')"),
    ("ray_inner_all_tauk", "mean ray", "inner border, order-3 lines with their own small divisor taken out of tau"),
    ("ray_overlap_tauk", "mean ray", "first overlap, the same twist"),
    ("ray_inner_all_x", "mean ray", "inner border with the fixed-point shift added to the half-width"),
    ("ray_overlap_x", "mean ray", "first overlap, the same half-width"),
    ("cov_centre", "coverage, fixed design", "half of the rays have passed a centre of order <= 4 (no width)"),
    ("cov_le2_exact", "coverage, fixed design", "half of the rays have passed a centre of order 1 or 2"),
    ("cov_le3_exact", "coverage, fixed design", "half of the rays have passed a centre of order <= 3"),
    ("covz_zone_cum", "coverage, fixed design", "half of the rays have entered a zone (inner border) or passed a centre of order 1, 2"),
    ("covz_zone_now", "coverage, fixed design", "half of the rays are inside a zone or beyond a centre of order 1, 2 (inner and outer border)"),
    ("covz_zone_pass", "coverage, fixed design", "half of the rays are inside a zone or beyond any centre"),
    ("covz_overlap_now", "coverage, fixed design", "half of the rays are inside two zones or beyond a centre of order 1, 2 (the 'opposite idea')"),
    ("covz_overlap_cum", "coverage, fixed design", "half of the rays have been inside two zones or are beyond a centre of order 1, 2"),
    ("draw_centre", "coverage, stored draws", "as cov_centre on the measurement's own draws"),
    ("draw_zone_cum", "coverage, stored draws", "as covz_zone_cum on the measurement's own draws"),
    ("draw_zone_now", "coverage, stored draws", "as covz_zone_now on the measurement's own draws"),
]
TUNE = ["rho_S2", "cov_centre", "covz_zone_cum", "covz_zone_now", "ray_inner_all", "ray_overlap", "covz_overlap_cum"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--boot", type=int, default=2000)
    args = ap.parse_args()
    t0 = time.time()
    df, _ = W.load()
    cand = pd.read_csv(W.OUT / "candidates.csv")
    assert (cand["orbit_id"].values == df["orbit_id"].values).all()
    preds = {c: cand[c].to_numpy(float) for c, _, _ in CANDS}
    scores = {c: W.score(df, p, n_boot=args.boot) for c, p in preds.items()}
    tb = W.transfer_boot(df, preds, "rho_S2", n_boot=args.boot)
    tb_all = W.transfer_boot(df, preds, "rho_S2", names=("opened", "R4", "pilot2", "R3", "R2b"), n_boot=args.boot)
    # pilot1: all 31 radii are above the ladder (1e-2); count predictions above it
    p1 = (df["set"] == "pilot1").to_numpy()
    pilot1 = {c: int(np.sum(p[p1] > 0.01)) for c, p in preds.items()}
    # tuned variants: one constant c, or the share q, tuned on the opened family only
    tuned = {}
    for c in TUNE:
        m = scores[c]["sets"]["opened"]["med"]
        f = 10 ** m
        s = W.score(df, preds[c] * f, n_boot=0)
        tuned[c + " x c"] = {"c": f, "tuned_on": "opened: median log ratio set to 0", "score": s}
    best_q, best = None, None
    for col in [x for x in cand.columns if x.startswith("cov_centre_q")]:
        s = W.score(df, cand[col].to_numpy(float), n_boot=0)
        m = abs(s["sets"]["opened"]["med"])
        if best is None or m < best:
            best, best_q, best_s = m, col, s
    tuned["cov_centre, share q tuned"] = {"q": int(best_q[-2:]) / 100, "tuned_on": "opened: |median log ratio| smallest over q in 0.10, 0.16, 0.20, 0.25, 0.30, 0.40, 0.50",
                                          "score": best_s}
    # paired bootstrap of the near-pair accuracy against rho_S2, tuned variants included
    npreds = dict(preds)
    for c in TUNE:
        npreds[c + " x c"] = preds[c] * tuned[c + " x c"]["c"]
    npreds["cov_centre, share q tuned"] = cand[best_q].to_numpy(float)
    nbt = W.near_boot(df, npreds, "rho_S2", n_boot=args.boot)
    out = {"label": W.LABEL, "boot": args.boot, "near_boot": nbt, "seed": W.SEED, "candidates": {c: {"group": g, "text": t} for c, g, t in CANDS},
           "scores": scores, "transfer_boot": tb, "transfer_boot_R2b_all": tb_all, "pilot1_predicted_above_ladder_of_31": pilot1,
           "tuned": tuned, "seconds": None}
    out["seconds"] = time.time() - t0
    W.dump(out, W.OUT / "scores.json")

    f = W.fmt
    md = ["# Experiment 105: scores (DEVELOPMENT PHASE, EXPLORATORY)", "",
          f"Written by `experiments/105_refine_widths/w04_score.py`; every number is in `results/105_refine_widths/scores.json`. "
          f"Outcome label: v2 (candidate c of experiment 100). Log ratio = log10(measured rho_50 / predicted radius); above 0 the "
          f"prediction is too strict. Bootstrap: {args.boot} replicates over orbits, seed {W.SEED}.", ""]
    md += ["## T1. Median and 16-84 % range of the log ratio, orbits whose measured radius is inside the ladder", "",
           "Cell: median [16 %, 84 %], number of orbits used. An orbit is left out when its predicted radius is infinite (column `inf`: "
           "count over opened, R4, pilot2, R3, R2b).", "",
           "| candidate | group | " + " | ".join(W.SCORE_SETS) + " | inf |", "|---|---|" + "---|" * (len(W.SCORE_SETS) + 1)]
    for c, g, _ in CANDS:
        S = scores[c]["sets"]
        cells = [f"{f(S[s]['med'])} [{f(S[s]['p16'])}, {f(S[s]['p84'])}], {S[s]['n_ratio']}" for s in W.SCORE_SETS]
        ninf = sum(S[s]["n_inf"] for s in ("opened", "R4", "pilot2", "R3", "R2b"))
        md.append(f"| `{c}` | {g} | " + " | ".join(cells) + f" | {ninf} |")
    md += ["", "## T2. Transfer", "",
           "Sets: opened, R4, pilot2, R3, R2b with at least 20 turns. `range`, `sd`: range and standard deviation of the five per-set "
           "medians of T1. `pooled half`: half the 16-84 % width of the pooled log ratios about their common median, every set weighted "
           "equally; `pooled rms`: root mean square about it. Brackets: 95 % bootstrap interval; `minus rho_S2`: paired difference "
           "(negative = better than rho_S2). Last columns: the same range and pooled half with all of R2b in place of the restricted set.", "",
           "| candidate | range | range minus rho_S2 | sd | pooled half | pooled half minus rho_S2 | pooled rms | sets with a median | range, R2b all | pooled half, R2b all |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    iv = lambda v: f"{f(v[0])} [{f(v[1])}, {f(v[2])}]"
    for c, g, _ in CANDS:
        t, b, ba = scores[c]["transfer"], tb[c], tb_all[c]
        if t is None:
            md.append(f"| `{c}` | - | - | - | - | - | - | 0 | - | - |")
            continue
        md.append(f"| `{c}` | {iv(b['med_range'])} | {iv(b['med_range_minus_ref'])} | {f(t['med_sd'])} | {iv(b['pooled_half_w'])} | "
                  f"{iv(b['pooled_half_w_minus_ref'])} | {f(t['pooled_rms_w'])} | {t['n_sets']} | {f(ba['med_range'][0])} | {f(ba['pooled_half_w'][0])} |")
    md += ["", "## T3. Spearman rank correlation of the predicted radius with the measured radius", "",
           "All orbits of the set; a censored radius enters with its coded value, an infinite prediction as the largest. "
           "Brackets: 95 % bootstrap interval.", "",
           "| candidate | " + " | ".join(W.SCORE_SETS) + " |", "|---|" + "---|" * len(W.SCORE_SETS)]
    for c, g, _ in CANDS:
        S = scores[c]["sets"]
        md.append(f"| `{c}` | " + " | ".join(
            f"{f(S[s]['spearman'])} [{f(S[s]['spearman_lo'])}, {f(S[s]['spearman_hi'])}]" for s in W.SCORE_SETS) + " |")
    md += ["", "## T4. Yes/no reading on the (orbit, rung) pairs within half a decade of the measured radius", "",
           "Share of pairs for which [rung <= predicted radius] equals Z = [share of regular neighbours >= 1/2]. Number of pairs: "
           + ", ".join(f"{s} {scores['rho_S2']['sets'][s]['near_n']}" for s in W.SCORE_SETS) + ". Last column: pilot1 (all 31 measured radii lie "
           "above the ladder top 0.01): orbits whose predicted radius is above 0.01.", "",
           "| candidate | " + " | ".join(W.SCORE_SETS) + " | pilot1 above 0.01 (of 31) |", "|---|" + "---|" * (len(W.SCORE_SETS) + 1)]
    for c, g, _ in CANDS:
        S = scores[c]["sets"]
        md.append(f"| `{c}` | " + " | ".join(f(S[s]["near_acc"], 3) for s in W.SCORE_SETS) + f" | {pilot1[c]} |")
    md += ["", "## T5. Variants with one number tuned on the opened family only", "",
           "`x c`: the radius times a constant chosen so that the median log ratio of the opened family is 0. The transfer scores of "
           "T2 do not change under a constant; the medians and the yes/no reading do.", "",
           "| variant | tuned number | medians: " + ", ".join(W.SCORE_SETS) + " | near-pair accuracy: " + ", ".join(W.SCORE_SETS) + " |", "|---|---|---|---|"]
    for name, t in tuned.items():
        S = t["score"]["sets"]
        num = f"c = {t['c']:.3f}" if "c" in t else f"q = {t['q']:.2f}"
        md.append(f"| `{name}` | {num} | " + ", ".join(f(S[s]["med"]) for s in W.SCORE_SETS) + " | "
                  + ", ".join(f(S[s]["near_acc"], 3) for s in W.SCORE_SETS) + " |")
    md += ["", "## T6. Near-pair accuracy against rho_S2, paired bootstrap", "",
           "Accuracy as in T4. `mean of sets`: unweighted mean over opened, R4, pilot2, R3, R2b with at least 20 turns. "
           "Difference = candidate minus `rho_S2` (c = 1) on the same resamples; brackets: 95 % interval.", "",
           "| candidate | mean of sets | difference | " + " | ".join(f"difference, {s}" for s in W.TRANSFER_SETS) + " |",
           "|---|---|---|" + "---|" * len(W.TRANSFER_SETS)]
    for c in list(preds) + [x for x in npreds if x not in preds]:
        b = nbt[c]
        md.append(f"| `{c}` | {f(b['mean_sets'][0], 3)} | {iv(b['mean_sets_minus_ref'])} | "
                  + " | ".join(iv(b[s + "_minus_ref"]) for s in W.TRANSFER_SETS) + " |")
    md += ["", "## Candidates", ""] + [f"- `{c}` ({g}): {t}" for c, g, t in CANDS]
    (W.OUT / "scores.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
