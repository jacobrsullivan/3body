"""DEVELOPMENT, exploratory. Step 4: every candidate under the one scoring function.

Reads results/104_dev_master/dev_orbits.parquet and results/105_refine_geometry/candidates.parquet.
For every raw candidate of g_cands.RAW, and for its calibrated version `<name>_cal` (multiplied by
the one number c that sets the median of log10(measured / predicted) on the opened family to
zero; c is tuned on the opened family only), g_score.score_candidate gives the per-set and the
transfer scores. A third reference, `ref_const`, predicts the median measured radius of the opened
family for every orbit (one tuned number).

Transfer bootstrap: 1,000 replicates; in each the orbits are resampled inside every set of
g_score.TRANSFER_SETS (same indices for every candidate, seed [20261228, 5]); stored are the 95 %
interval of the standard deviation of the per-set medians and of the pooled half width, and the
share of replicates in which the candidate's value is below that of ref_S2 (paired).
These statistics do not change when a candidate is multiplied by a constant.

Writes scores.json, scores.md, log_ratios.csv. Run: .env/bin/python experiments/105_refine_geometry/g04_score.py
"""
import json
import time

import numpy as np
import pandas as pd

import g_cands as GC
import g_lib as GL
import g_score as GS
from g_lib import M

N_TBOOT = 1000
SEED_TBOOT = [20261228, 5]


def transfer_boot(D, lr, idx_sets):
    """Per replicate: sd of the per-set medians, their range, pooled half width."""
    masks = [np.flatnonzero(GS.set_mask(D, n)) for n in GS.TRANSFER_SETS]
    out = np.empty((len(idx_sets), 3))
    for b, picks in enumerate(idx_sets):
        meds, pool = [], []
        for m, p in zip(masks, picks):
            v = lr[m[p]]
            v = v[np.isfinite(v)]
            meds.append(np.median(v) if len(v) else np.nan)
            pool.append(v)
        pool = np.concatenate(pool)
        p16, p84 = np.percentile(pool, [16, 84])
        out[b] = (np.nanstd(meds, ddof=1), np.nanmax(meds) - np.nanmin(meds), (p84 - p16) / 2)
    return out


def main():
    t0 = time.time()
    D = pd.read_parquet(GL.MASTER / "dev_orbits.parquet")
    D = D[D["set"].isin(GL.SETS_USED)].reset_index(drop=True)
    C = pd.read_parquet(GL.OUT / "candidates.parquet")
    C = D[["set", "orbit_id"]].merge(C, on=["set", "orbit_id"], validate="one_to_one")
    assert (C["orbit_id"].to_numpy() == D["orbit_id"].to_numpy()).all()
    opened = GS.set_mask(D, "opened")
    preds, tuned_c = {}, {}
    for n in GC.RAW:
        p = C[n].to_numpy(dtype=float)
        preds[n] = p
        lr = GS.log_ratio(D, p)
        c = 10.0 ** np.nanmedian(lr[opened])
        tuned_c[n] = float(c)
        if n != "ref_L":
            preds[n + "_cal"] = p * c
    in_op = opened & (D["rho50_code_v2_final"].to_numpy() == 0)
    r_const = float(np.median(D["rho50_v2_final"].to_numpy()[in_op]))
    preds["ref_const"] = np.full(len(D), r_const)
    rng = np.random.default_rng(SEED_TBOOT)
    sizes = [int(GS.set_mask(D, n).sum()) for n in GS.TRANSFER_SETS]
    idx_sets = [[rng.integers(0, s, s) for s in sizes] for _ in range(N_TBOOT)]
    scores, lrs, tb = {}, {}, {}
    for n, p in preds.items():
        scores[n] = GS.score_candidate(D, p)
        lrs[n] = GS.log_ratio(D, p)
        tb[n] = transfer_boot(D, lrs[n], idx_sets)
    for n in preds:
        b, ref = tb[n], tb["ref_S2"]
        scores[n]["transfer_boot"] = {
            "set_median_sd_ci": [float(x) for x in np.percentile(b[:, 0], [2.5, 97.5])],
            "set_median_range_ci": [float(x) for x in np.percentile(b[:, 1], [2.5, 97.5])],
            "pooled_half_width_ci": [float(x) for x in np.percentile(b[:, 2], [2.5, 97.5])],
            "share_sd_below_ref_S2": float(np.mean(b[:, 0] < ref[:, 0] - 1e-12)),
            "share_pooled_below_ref_S2": float(np.mean(b[:, 2] < ref[:, 2] - 1e-12)),
            "sd_minus_ref_S2_ci": [float(x) for x in np.percentile(b[:, 0] - ref[:, 0], [2.5, 97.5])],
            "pooled_minus_ref_S2_ci": [float(x) for x in np.percentile(b[:, 2] - ref[:, 2], [2.5, 97.5])]}
        scores[n]["tuned_numbers"] = ({"c": tuned_c[n[:-4]]} if n.endswith("_cal") else {})
    scores["ref_const"]["tuned_numbers"] = {"radius": r_const}
    tuned = json.loads((GL.OUT / "tuned.json").read_text())
    for n in ("frac", "frac_or_second", "frac_open", "frac_prim"):
        scores[n]["tuned_numbers"] = {"f12": tuned["f12"], "f3": tuned["f3"]}
        scores[n + "_cal"]["tuned_numbers"].update(f12=tuned["f12"], f3=tuned["f3"])
    # paired bootstrap of the near-pair accuracy against ref_S2 (orbits resampled inside each set)
    rngn = np.random.default_rng([20261228, 6])
    nc = {n: GS.near_counts(D, p) for n, p in preds.items()}
    for name in GS.SCORE_SETS:
        mi = np.flatnonzero(GS.set_mask(D, name))
        picks = [mi[rngn.integers(0, len(mi), len(mi))] for _ in range(N_TBOOT)]
        ref = np.array([nc["ref_S2"][1][j].sum() / max(nc["ref_S2"][0][j].sum(), 1) for j in picks])
        for n in preds:
            v = np.array([nc[n][1][j].sum() / max(nc[n][0][j].sum(), 1) for j in picks])
            scores[n]["sets"][name]["near_acc_ci"] = [float(x) for x in np.percentile(v, [2.5, 97.5])]
            scores[n]["sets"][name]["near_acc_minus_ref_S2"] = float(scores[n]["sets"][name]["near_acc"] - scores["ref_S2"]["sets"][name]["near_acc"])
            scores[n]["sets"][name]["near_acc_minus_ref_S2_ci"] = [float(x) for x in np.percentile(v - ref, [2.5, 97.5])]
    scores["ref_L"]["tuned_numbers"] = {"log10_a": GC.L_COEF[0], "b": GC.L_COEF[1]}
    M.write_json(GL.OUT / "scores.json", {"n_boot_spearman": GS.N_BOOT, "n_boot_transfer": N_TBOOT,
                                          "calibration_c_tuned_on_opened": tuned_c, "ref_const_radius": r_const,
                                          "tuned": {k: tuned[k] for k in ("f12", "f3", "f4_fixed")}, "candidates": scores})
    L = D[["set", "orbit_id", "rho50_v2_final", "rho50_code_v2_final", "turns_slow_angle"]].copy()
    for n in preds:
        L["lr_" + n] = lrs[n]
    L.to_csv(GL.OUT / "log_ratios.csv", index=False)
    # ---- markdown ----
    md = ["# Experiment 105: scores (DEVELOPMENT phase, exploratory)", "",
          "Written by `experiments/105_refine_geometry/g04_score.py`. Label v2, final horizon. "
          "`med` = median of log10(measured rho_50 / predicted) over the orbits inside the ladder; `hw` = half of the "
          "16 % to 84 % range; `rs` = Spearman rank correlation with its 95 % bootstrap interval; `acc` = share of "
          "(orbit, rung) pairs within half a decade of the measured radius that the rule \"regular at rho when rho <= "
          "predicted\" gets right. `_cal`: multiplied by one number c tuned on the opened family.", ""]
    order = ["ref_S2", "ref_S2_cal", "ref_L", "ref_const"] + [n for n in preds if not n.startswith("ref_")]
    md += ["## Transfer (sets: " + ", ".join(GS.TRANSFER_SETS) + ")", "",
           "| candidate | tuned numbers | sd of set medians [95 %] | range of set medians | pooled half width [95 %] | pooled rms | "
           "set-balanced half width | share of replicates with sd below ref_S2 | with pooled half width below ref_S2 | sd, R2b all | pooled half width, R2b all |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for n in order:
        s, t, b, t2 = scores[n], scores[n]["transfer"], scores[n]["transfer_boot"], scores[n]["transfer_R2ball"]
        tn = ", ".join(f"{k} = {v:.3g}" for k, v in s["tuned_numbers"].items()) or "none"
        md.append(f"| `{n}` | {tn} | {t['set_median_sd']:.3f} [{b['set_median_sd_ci'][0]:.3f}, {b['set_median_sd_ci'][1]:.3f}] | "
                  f"{t['set_median_range']:.3f} | {t['pooled_half_width']:.3f} [{b['pooled_half_width_ci'][0]:.3f}, {b['pooled_half_width_ci'][1]:.3f}] | "
                  f"{t['pooled_rms']:.3f} | {t['balanced_half_width']:.3f} | {b['share_sd_below_ref_S2']:.2f} | {b['share_pooled_below_ref_S2']:.2f} | "
                  f"{t2['set_median_sd']:.3f} | {t2['pooled_half_width']:.3f} |")
    for name in GS.SCORE_SETS:
        s0 = scores["ref_S2"]["sets"][name]
        md += ["", f"## Set `{name}` ({s0['n']} orbits, {s0['n_inside']} with the measured radius inside the ladder)", "",
               "| candidate | scored | no finite radius | med | p16 | p84 | hw | rs [95 %] | rs, all orbits (coded) | near pairs | acc |",
               "|---|---|---|---|---|---|---|---|---|---|---|"]
        for n in order:
            s = scores[n]["sets"][name]
            md.append(f"| `{n}` | {s['n_scored']} | {s['n_pred_inf']} | {s['med']:+.3f} | {s['p16']:+.3f} | {s['p84']:+.3f} | {s['half_width']:.3f} | "
                      f"{s['spearman']:.3f} [{s['spearman_ci'][0]:.3f}, {s['spearman_ci'][1]:.3f}] | {s['spearman_coded']:.3f} | "
                      f"{s['near_pairs']} | {s['near_acc']:.3f} |")
    md += ["", "## Candidates", ""] + [f"- `{k}`: {v}" for k, v in GC.DESCRIPTION.items()]
    md += ["- `ref_const`: the median measured radius of the opened family for every orbit.", ""]
    (GL.OUT / "scores.md").write_text("\n".join(md))
    print("sets:", GS.SCORE_SETS)
    for n in order:
        print(GS.one_line(n, scores[n]))
    print(round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
