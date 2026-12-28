#!/usr/bin/env python
"""Counts, cloud-to-cloud differences and timing of the two tables of the
second code.  Reads dev_second.csv and standin_second.csv only; no file of the
library is read.

    python -B summarise.py dev_second.csv standin_second.csv summary.json

Written 27 December 2026 by an AI research agent (label "second-code").
For the tables of r4second 1.2 (label "second-code-amend"): a flag that is not
formed for a cloud gets no count (null) in place of a count of 0.
"""
import csv
import json
import sys
from collections import Counter

import numpy as np


def fl(x):
    return float(x) if x not in ("", None) else float("nan")


def stats(v):
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    if len(v) == 0:
        return None
    return dict(n=int(len(v)), median=float(np.median(v)), p99=float(np.percentile(v, 99)), largest=float(v.max()),
                above_0p5_percent=int(np.sum(v > 0.005)), above_1_percent=int(np.sum(v > 0.01)),
                above_1e_4=int(np.sum(v > 1e-4)))


def table(path):
    rows = list(csv.DictReader(open(path)))
    out = dict(file=path.split("/")[-1], rows=len(rows))
    out["status"] = dict(Counter(r["status"] for r in rows))
    out["abstain_or_failed_by_case"] = dict(Counter(r["case"] for r in rows if r["status"] in ("abstain", "failed")))
    ok = [r for r in rows if r["status"] == "radius"]
    out["second_cloud_without_value"] = sum(1 for r in ok if r["P_R_s2"] == "")
    out["own_cloud_without_value"] = sum(1 for r in ok if r["P_R_own"] == "")
    out["K_text_check_equals_K"] = sum(1 for r in rows if r["K"] != "" and r["K_text_check"] == r["K"])
    out["K_m_pairs"] = dict(Counter("K=%s m=(%s,%s)" % (r["K"], r["m_1"], r["m_2"]) for r in rows))
    fc = {}
    for tag in ("s1", "s2", "own"):
        # a flag whose cell is empty on every row is not formed for this cloud
        # (r4second 1.2: the flags of step R4-12 for the second cloud, [A1.18]): no count
        fc[tag] = {k: (sum(1 for r in ok if r["%s_%s" % (k, tag)] == "1")
                       if any(r["%s_%s" % (k, tag)] != "" for r in ok) else None)
                   for k in ("flag_cap_R", "flag_cap_V", "flag_noline_R", "flag_noline_V", "flag_ill_R", "flag_ill_V",
                             "flag_signdef_carrier")}
        fc[tag]["carrier_class_R"] = dict(Counter(r["carrier_class_R_" + tag] for r in ok))
        fc[tag]["carrier_class_V"] = dict(Counter(r["carrier_class_V_" + tag] for r in ok))
    out["flags"] = fc
    out["flag_krein_differs"] = sum(1 for r in rows if r["flag_krein_differs"] == "1")
    out["flag_turning_above_8"] = sum(1 for r in rows if r["flag_turning_above_8"] == "1")
    out["turning_points"] = dict(Counter(r["turning_points"] for r in ok))
    out["eig_miss_largest"] = max(fl(r["eig_miss"]) for r in ok) if ok else None
    out["sv_ratio_smallest"] = min(fl(r["sv_ratio_min"]) for r in ok) if ok else None
    out["rho_S2_without_value"] = sum(1 for r in ok if r["rho_S2"] == "")
    out["flags_equal_between_clouds"] = {}
    for tag in ("s2", "own"):
        out["flags_equal_between_clouds"][tag] = {
            k: (sum(1 for r in ok if r[k + "_s1"] == r["%s_%s" % (k, tag)])
                if any(r["%s_%s" % (k, tag)] != "" for r in ok) else None)
            for k in ("flag_cap_R", "flag_cap_V", "flag_ill_R", "flag_ill_V", "flag_signdef_carrier", "carrier_R", "carrier_V")}
    diff = {}
    for tag in ("s2", "own"):
        diff[tag + "_against_s1"] = {
            q: stats([abs(fl(r["%s_%s" % (q, tag)]) / fl(r[q + "_s1"]) - 1.0) for r in ok])
            for q in ("P_R", "P_V", "E_perp", "rho_geo", "rho_res")}
    out["relative_differences"] = diff
    sets = Counter(r["id"].split("#")[0] if "#" in r["id"] else "-".join(r["id"].split("-")[:2]) for r in rows)
    per_set = {}
    for s in sets:
        rs = [r for r in ok if (r["id"].split("#")[0] if "#" in r["id"] else "-".join(r["id"].split("-")[:2])) == s]
        per_set[s] = dict(n=sets[s], radius=len(rs),
                          s2_P_R_largest=max((abs(fl(r["P_R_s2"]) / fl(r["P_R_s1"]) - 1) for r in rs), default=None),
                          own_P_R_largest=max((abs(fl(r["P_R_own"]) / fl(r["P_R_s1"]) - 1) for r in rs), default=None),
                          s2_P_V_largest=max((abs(fl(r["P_V_s2"]) / fl(r["P_V_s1"]) - 1) for r in rs), default=None),
                          own_P_V_largest=max((abs(fl(r["P_V_own"]) / fl(r["P_V_s1"]) - 1) for r in rs), default=None),
                          cpu_total_median=float(np.median([fl(r["cpu_total"]) for r in rs])) if rs else None,
                          cpu_total_largest=max((fl(r["cpu_total"]) for r in rs), default=None),
                          cpu_integration_median=float(np.median([fl(r["cpu_integration"]) for r in rs])) if rs else None,
                          cpu_integration_largest=max((fl(r["cpu_integration"]) for r in rs), default=None),
                          period_median=float(np.median([fl(r["period"]) for r in rs])) if rs else None,
                          period_largest=max((fl(r["period"]) for r in rs), default=None),
                          steps_fine_median=float(np.median([fl(r["steps_fine"]) for r in rs])) if rs else None,
                          steps_fine_largest=max((fl(r["steps_fine"]) for r in rs), default=None))
    out["per_set"] = per_set
    cpu = {}
    for c in ("cpu_total", "cpu_integration", "cpu_geometry", "cpu_s1", "cpu_s2", "cpu_own"):
        v = np.array([fl(r[c]) for r in ok])
        cpu[c] = dict(median=float(np.median(v)), largest=float(v.max()), smallest=float(v.min()), sum=float(v.sum()))
    v = np.array([fl(r["cpu_total"]) - fl(r["cpu_own"]) for r in ok])
    cpu["cpu_total_without_own_directions"] = dict(median=float(np.median(v)), largest=float(v.max()))
    v = np.array([fl(r["cpu_total"]) - fl(r["cpu_own"]) - fl(r["cpu_s2"]) for r in ok])
    cpu["cpu_total_registered_cloud_only"] = dict(median=float(np.median(v)), largest=float(v.max()))
    steps = np.array([fl(r["steps_fine"]) + fl(r["steps_flow"]) for r in ok])
    ci = np.array([fl(r["cpu_integration"]) for r in ok])
    T = np.array([fl(r["period"]) for r in ok])
    ca = np.array([fl(r["close_approaches"]) for r in ok])
    A = np.stack([np.ones_like(steps), steps], axis=1)
    coef = np.linalg.lstsq(A, ci, rcond=None)[0]
    cpu["integration_fit"] = dict(model="cpu_integration = a + b x (Taylor steps of the two integrations)",
                                  a=float(coef[0]), b_seconds_per_step=float(coef[1]),
                                  largest_residual=float(np.max(np.abs(A @ coef - ci))),
                                  steps_median=float(np.median(steps)), steps_largest=float(steps.max()))
    i = int(np.argmax(ci))
    cpu["largest_integration"] = dict(id=ok[i]["id"], period=float(T[i]), steps=float(steps[i]),
                                      close_approaches=float(ca[i]), cpu_integration=float(ci[i]),
                                      cpu_total=fl(ok[i]["cpu_total"]))
    i = int(np.argmax(T))
    cpu["longest_period"] = dict(id=ok[i]["id"], period=float(T[i]), steps=float(steps[i]),
                                 close_approaches=float(ca[i]), cpu_integration=float(ci[i]),
                                 cpu_total=fl(ok[i]["cpu_total"]))
    bins = [(0, 10), (10, 100), (100, 300), (300, 600), (600, 1000)]
    cpu["by_period"] = [dict(period_from=a, period_to=b, n=int(np.sum((T >= a) & (T < b))),
                             cpu_integration_median=float(np.median(ci[(T >= a) & (T < b)])) if np.any((T >= a) & (T < b)) else None,
                             cpu_integration_largest=float(ci[(T >= a) & (T < b)].max()) if np.any((T >= a) & (T < b)) else None,
                             steps_median=float(np.median(steps[(T >= a) & (T < b)])) if np.any((T >= a) & (T < b)) else None)
                        for a, b in bins]
    out["cpu_seconds"] = cpu
    return out


def main():
    dev, sti, outp = sys.argv[1:4]
    res = dict(dev=table(dev), standin=table(sti))
    json.dump(res, open(outp, "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
