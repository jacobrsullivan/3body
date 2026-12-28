"""Experiment 071: smaller numbers of the pilot README recomputed from its raw outputs
(section 6.1 table, binomial statements of section 7, the 'departed' statements, class counts
against the proposed minima). No integration. Output: small_checks.json.

    .env/bin/python experiments/071_regular_pilot_verify/07_small_checks.py
"""
from __future__ import annotations

import collections
import json

import v_common as V
from v_common import OUT

import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402


def main():
    out = {}
    for fam in V.FAMILIES:
        prep, sample, neigh = V.load_family(fam)
        ps = [prep[s["id"]] for s in sample["sample"]]
        clo_c = np.array([p["refine"]["closure_catalogue"] for p in ps])
        clo_u = np.array([p["refine"]["closure_used"] for p in ps])
        dm = np.array([abs(p["label"]["margin"] - s["margin_family"]) for p, s in zip(ps, sample["sample"])])
        d = {"sampled": len(ps), "verdicts_family": sample["verdicts_family"],
             "undecided_by_stratum": sample.get("undecided_by_stratum"),
             "closure_catalogue_median_max": [float(np.median(clo_c)), float(clo_c.max())],
             "refined_accepted": int(sum(p["refine"]["accepted"] for p in ps)),
             "refine_methods": dict(collections.Counter(p["refine"].get("method") for p in ps)),
             "closure_used_median_max": [float(np.median(clo_u)), float(clo_u.max())],
             "largest_margin_change_by_refinement": float(dm.max()),
             "sign_changed": int(sum((p["label"]["margin"] > 0) != (s["margin_family"] > 0) for p, s in zip(ps, sample["sample"]))),
             "twist_status_S_bin_1": dict(collections.Counter(p["twist"]["status"] for p in ps if p["S_bin"] == 1)),
             "not_refined": [(V.short(p["id"]), p["refine"].get("state_shift"), p["label"]["margin"], p["label"]["margin_err"], p["label"]["verdict"])
                             for p in ps if not p["refine"]["accepted"]]}
        # 'departed': change of the share at rho = 1e-4 (drift on, and drift off)
        ch = []
        for s in sample["sample"]:
            r0 = [r for r in neigh[s["id"]] if r["rho_index"] == 0]
            for name, kw in (("drift on", {}), ("drift off", {"drift": None})):
                a = sum(V.my_label(r, 2000, **kw) == "regular" for r in r0) / len(r0)
                b = sum(V.my_label(r, 2000, amplification=None, **kw) == "regular" for r in r0) / len(r0)
                if b - a > 0.06:
                    ch.append([name, V.short(s["id"]), s["stratum"], round(a, 3), round(b, 3)])
        d["orbits_where_departed_changes_share_by_more_than_0.06"] = ch
        ys = []
        for s in sample["sample"]:
            r0 = [r for r in neigh[s["id"]] if r["rho_index"] == 0]
            ys.append(int(sum(V.my_label(r, 2000) == "regular" for r in r0) / len(r0) >= 0.9))
        d["class_counts_Y1_Y0"] = [int(sum(ys)), int(len(ys) - sum(ys))]
        d["meets_minimum_20_per_class"] = bool(min(d["class_counts_Y1_Y0"]) >= 20)
        blocks = collections.Counter(s["block"] for s in sample["sample"])
        by1 = collections.Counter(s["block"] for s, y in zip(sample["sample"], ys) if y == 1)
        d["blocks_n_and_Y1"] = {b: [blocks[b], by1.get(b, 0)] for b in sorted(blocks)}
        d["blocks_with_at_least_8"] = int(sum(v >= 8 for v in blocks.values()))
        d["blocks_with_both_classes"] = int(sum(0 < by1.get(b, 0) < blocks[b] for b in blocks))
        out[fam] = d
    out["binomial"] = {
        "P(Y=1 | true share 0.9, 32 draws, needs 29)": float(stats.binom.sf(28, 32, 0.9)),
        "P(Y=1 | true share 0.9, 64 draws, needs 58)": float(stats.binom.sf(57, 64, 0.9)),
        "wilson_halfwidth_share_0.9_n32": (lambda a: (a[1] - a[0]) / 2)(V.wilson(29, 32)),
        "wilson_halfwidth_share_0.9_n64": (lambda a: (a[1] - a[0]) / 2)(V.wilson(58, 64)),
        "wilson_lower_8_of_8": V.wilson(8, 8)[0], "wilson_lower_32_of_32": V.wilson(32, 32)[0],
        "wilson_lower_20_of_20": V.wilson(20, 20)[0], "wilson_lower_35_of_35": V.wilson(35, 35)[0],
        "upper95_zero_of_40": 1 - 0.05 ** (1 / 40), "upper95_zero_of_160": 1 - 0.05 ** (1 / 160)}
    V.write_json(OUT / "small_checks.json", out)
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
