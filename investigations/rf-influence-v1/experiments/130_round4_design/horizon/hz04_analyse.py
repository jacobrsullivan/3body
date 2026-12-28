"""Experiment 130, scout "horizon", step 4: tables of the long-horizon development run.
No integration. Reads long_plan.json and long_neighbours.jsonl of the output folder, and the
stored main records of round 3 (read-only) for the check at 1,000 and 2,000 periods.

DEVELOPMENT PHASE of round 4. Exploratory.

For each orbit of the plan: the share of regular neighbours (label v2) on the planned rungs and
rho_50 at 1,000, 2,000, 4,000, 8,000, 16,000 and 32,000 periods (same neighbours at every
horizon); the change of log10 rho_50 per doubling and per fourfold step; its sampling error from
a paired resampling of the 32 draw indices (the same resampled indices at every rung and
horizon); neighbours that change label per doubling, by direction, by kind and by the place of
the rung relative to rho_50 at 2,000 periods; energy errors; CPU.

Run:  .env/bin/python -B experiments/130_round4_design/horizon/hz04_analyse.py
Writes long_orbits.csv, long_summary.json, long_tables.md into results/130_round4_design/horizon/.
"""
from __future__ import annotations

import collections
import csv
import json
import math

import hz_lib as H
from hz_lib import np

ZONES = (("at most 0.5 x rho_50", -math.inf, 0.5), ("0.5 to 1 x rho_50", 0.5, 1.0), ("1 to 2 x rho_50", 1.0, 2.0),
         ("above 2 x rho_50", 2.0, math.inf))
N_BOOT = 2000
SEED = 20261227


def zone_of(rho, r50):
    q = rho / r50 / (1.0 + 1e-9)           # a rung that sits on rho_50 belongs to the zone below it
    for name, lo, hi in ZONES:
        if lo < q <= hi:
            return name
    return ZONES[-1][0]


def rho50_fast(rhos, shares):
    """The frozen rule (rfi.neighbourhood.regular_radius + codes), for the resampling loop."""
    if shares[0] < 0.5:
        return rhos[0] / 3.0, -1
    for i in range(len(rhos) - 1):
        a, b = shares[i], shares[i + 1]
        if a >= 0.5 > b:
            w = (a - 0.5) / (a - b)
            return math.exp(math.log(rhos[i]) + w * (math.log(rhos[i + 1]) - math.log(rhos[i]))), 0
    return rhos[-1] * 3.0, 1


def main():
    print(H.BANNER, flush=True)
    plan = json.loads((H.OUT / "long_plan.json").read_text())
    hzs = [int(h) for h in plan["horizons"]]
    n_nb = int(plan["n_neighbours"])
    planned = {o["orbit"]: o for o in plan["orbits"]}
    by = collections.defaultdict(dict)
    extra = 0
    for r in H.read_jsonl(H.OUT / "long_neighbours.jsonl"):
        if r["orbit"] in planned and int(r["rho_index"]) in planned[r["orbit"]]["rungs"]:
            by[r["orbit"]][(int(r["rho_index"]), int(r["k"]))] = r
        else:
            extra += 1
    rng = np.random.default_rng(SEED)
    tables, mains = {}, {}
    orbit_rows, boot_d = [], {}
    flip = collections.defaultdict(collections.Counter)       # (scope, step, zone) -> counts
    kinds = collections.defaultdict(collections.Counter)
    persist = collections.Counter()
    check = collections.Counter()
    energy_all, energy_alive = [], []
    cpu = collections.defaultdict(float)
    cpu_alive = collections.defaultdict(list)
    status = collections.Counter()
    megno_end = []
    incomplete = []
    for lab_, o in planned.items():
        s = o["set"]
        if s not in tables:
            tables[s] = {r["row"]: r for r in H.table_rows(s)}
            mains[s] = H.neighbours_by_orbit(s, "main")
        trow = tables[s][o["row"]]
        mu, lad = float(trow["mu"]), H.ladder_of(s)
        recs = by.get(lab_, {})
        js = list(o["rungs"])
        if len(recs) != len(js) * n_nb or any(r.get("status") == "error" or r.get("linear_error") for r in recs.values()):
            incomplete.append({"orbit": lab_, "records": len(recs), "planned": len(js) * n_nb})
            continue
        # label matrix [horizon][rung][k]
        L = {hz: np.zeros((len(js), n_nb), bool) for hz in hzs}
        labs = {}
        for (j, k), r in recs.items():
            for hz in hzs:
                la = H.label_of(r, hz, mu)
                labs[(j, k, hz)] = la
                L[hz][js.index(j), k] = la == "regular_near"
            status[r["status"]] += 1
            cpu[s] += r.get("cpu_total", 0.0)
            energy_all.append(float(r.get("energy_err", 0.0)))
            if r["horizons"][str(hzs[-1])].get("alive"):
                energy_alive.append(float(r["horizons"][str(hzs[-1])]["energy_err"]))
                cpu_alive[s].append(r.get("cpu_total", 0.0))
                megno_end.append((labs[(j, k, hzs[-1])], float(r["horizons"][str(hzs[-1])]["megno"])))
        # check against the stored main records at 1,000 and 2,000 periods
        for m in mains[s][trow["orbit_id"]]:
            key = (int(m["rho_index"]), int(m["k"]))
            if key in recs:
                for hz in (1000, 2000):
                    check["labels_compared"] += 1
                    check["labels_equal"] += H.label_of(m, hz, mu) == labs[(key[0], key[1], hz)]
                    a, b = recs[key]["horizons"][str(hz)], m["horizons"][str(hz)]
                    same = all(a.get(f) == b.get(f) for f in ("alive", "megno", "excursion", "energy_err"))
                    check["indicator_sets_identical"] += same
        rhos = [lad[j] for j in js]
        row = {"orbit": lab_, "set": s, "row": o["row"], "turns_min_2000": o["turns_min_2000"], "rungs": " ".join(str(j) for j in js),
               "rung_distances": " ".join(f"{x:g}" for x in rhos)}
        # At 1,000 and 2,000 periods the next rung above the plan is added from the STORED records of
        # round 3 (no new run), so that a share of exactly 1/2 at the top planned rung still has its
        # crossing. At the later horizons only the planned rungs exist; the lowest crossing does not
        # need a rung above it.
        M, RH, JS = {}, {}, {}
        jx = max(js) + 1
        for hz in hzs:
            M[hz], RH[hz], JS[hz] = L[hz], rhos, js
            if hz <= 2000 and jx < len(lad):
                extra_row = np.zeros(n_nb, bool)
                for m in mains[s][trow["orbit_id"]]:
                    if int(m["rho_index"]) == jx:
                        extra_row[int(m["k"])] = H.label_of(m, hz, mu) == "regular_near"
                M[hz], RH[hz], JS[hz] = np.vstack([L[hz], extra_row[None, :]]), rhos + [lad[jx]], js + [jx]
        series = {}
        for hz in hzs:
            sh = M[hz].mean(axis=1)
            series[hz] = rho50_fast(RH[hz], list(sh))
            v_frozen = H.rho50(lad, JS[hz], list(sh))
            if abs(v_frozen[0] - series[hz][0]) > 1e-12 * v_frozen[0] or v_frozen[1] != series[hz][1]:
                raise SystemExit("rho50_fast differs from the frozen rule")
            row[f"rho50_{hz}"], row[f"code_{hz}"] = series[hz]
            row[f"shares_{hz}"] = " ".join(f"{x:.3f}" for x in L[hz].mean(axis=1))
            row[f"n_regular_{hz}"] = int(L[hz].sum())
        if abs(series[2000][0] - float(trow["rho50_v2_final"])) > 1e-9 * series[2000][0]:
            raise SystemExit(f"{lab_}: rho_50 at 2,000 periods differs from the value of the frozen table")
        if abs(series[1000][0] - float(trow["rho50_v2_half"])) > 1e-9 * series[1000][0]:
            row["note"] = "rho_50 at 1,000 on these rungs differs from the value on the whole ladder"
        steps = [(hzs[i], hzs[i + 1]) for i in range(len(hzs) - 1)] + [(2000, 8000), (8000, 32000), (2000, 32000)]
        for ha, hb in steps:
            ok = series[ha][1] == 0 and series[hb][1] == 0
            row[f"dlog_{ha}_{hb}"] = H.dlog(series[ha][0], series[hb][0]) if ok else None
        # paired resampling of the draw indices
        bd = {st: [] for st in steps}
        for _ in range(N_BOOT):
            idx = rng.integers(0, n_nb, n_nb)
            bs = {hz: rho50_fast(RH[hz], list(M[hz][:, idx].mean(axis=1))) for hz in hzs}
            for ha, hb in steps:
                bd[(ha, hb)].append(H.dlog(bs[ha][0], bs[hb][0]) if bs[ha][1] == 0 and bs[hb][1] == 0 else np.nan)
        boot_d[lab_] = {st: np.asarray(v) for st, v in bd.items()}
        for ha, hb in ((2000, 8000), (8000, 32000), (2000, 32000)):
            v = boot_d[lab_][(ha, hb)]
            row[f"se_dlog_{ha}_{hb}"] = float(np.nanstd(v)) if np.isfinite(v).sum() > N_BOOT // 2 else None
        # flips per doubling
        r50 = series[2000][0]
        for i in range(len(hzs) - 1):
            ha, hb = hzs[i], hzs[i + 1]
            for ji, j in enumerate(js):
                z = zone_of(lad[j], r50)
                for k in range(n_nb):
                    a, b = bool(L[ha][ji, k]), bool(L[hb][ji, k])
                    for key in ((s, f"{ha}->{hb}", z), (s, f"{ha}->{hb}", "all rungs"), ("all", f"{ha}->{hb}", z), ("all", f"{ha}->{hb}", "all rungs"),
                                (lab_, f"{ha}->{hb}", "all rungs")):
                        c = flip[key]
                        c["n"] += 1
                        c["regular_at_first"] += a
                        c["lost"] += a and not b
                        c["gained"] += (not a) and b
                    if a and not b:
                        kinds[f"{ha}->{hb}"]["lost to " + labs[(j, k, hb)]] += 1
                        # does a neighbour lost here stay not regular at every later horizon?
                        later = [bool(L[h2][ji, k]) for h2 in hzs[i + 2:]]
                        persist["lost"] += 1
                        persist["lost_and_regular_again_later"] += any(later)
                    if (not a) and b:
                        kinds[f"{ha}->{hb}"]["gained from " + labs[(j, k, ha)]] += 1
        for i in range(len(hzs) - 1):
            c = flip[(lab_, f"{hzs[i]}->{hzs[i + 1]}", "all rungs")]
            row[f"lost_{hzs[i]}_{hzs[i + 1]}"], row[f"gained_{hzs[i]}_{hzs[i + 1]}"] = c["lost"], c["gained"]
        row["energy_err_max"] = max(float(r.get("energy_err", 0.0)) for r in recs.values())
        row["n_unreliable_at_32000"] = sum(labs[(j, k, hzs[-1])] == "unreliable" for (j, k) in recs)
        row["cpu_hours"] = sum(r.get("cpu_total", 0.0) for r in recs.values()) / 3600
        orbit_rows.append(row)

    cols = []
    for o in orbit_rows:
        for k in o:
            if k not in cols:
                cols.append(k)
    with open(H.OUT / "long_orbits.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for o in orbit_rows:
            w.writerow({k: ("" if o.get(k) is None else o.get(k)) for k in cols})

    # ---------------------------------------------------------------- summary
    summ = {"status": H.BANNER, "horizons": hzs, "n_orbits_planned": len(planned), "n_orbits_complete": len(orbit_rows), "incomplete": incomplete,
            "records_outside_the_plan": extra, "check_against_main_records": dict(check), "status_counts": dict(status)}
    md = ["# The long-horizon development run: 16 in-scope development orbits to 32,000 periods (hz04_analyse.py)", "", H.BANNER, "",
          f"Orbits complete: {len(orbit_rows)} of {len(planned)}. Records outside the plan (cost check on orbits that left the plan): {extra}. "
          f"Labels at 1,000 and 2,000 periods compared with the stored 2,000-period runs of round 3: {check['labels_equal']} of {check['labels_compared']} equal; "
          f"MEGNO, excursion, energy error and survival identical to the last digit for {check['indicator_sets_identical']} of {check['labels_compared']}.", "",
          "dlog = log10(rho_50 at the later horizon / rho_50 at the earlier one). se: standard deviation of dlog over 2,000 paired resamplings of the 32 draw indices (sampling error of the cloud; the orbit is fixed).", "",
          "## 1. rho_50 against the horizon, per orbit", "",
          "| Orbit | Turns of the slower rhythm in 2,000 periods | rho_50 at 1,000 | 2,000 | 4,000 | 8,000 | 16,000 | 32,000 | dlog 2,000 to 8,000 (se) | dlog 8,000 to 32,000 (se) | dlog 2,000 to 32,000 (se) |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]

    def cell(o, ha, hb):
        d, se = o.get(f"dlog_{ha}_{hb}"), o.get(f"se_dlog_{ha}_{hb}")
        return "-" if d is None else (f"{d:+.4f} ({se:.4f})" if se is not None else f"{d:+.4f}")
    for o in orbit_rows:
        md.append(f"| {o['orbit']} | {o['turns_min_2000']:.0f} | " + " | ".join(
            (f"{o[f'rho50_{hz}']:.4g}" + ("" if o[f"code_{hz}"] == 0 else f" (code {o[f'code_{hz}']:+d})")) for hz in hzs)
            + f" | {cell(o, 2000, 8000)} | {cell(o, 8000, 32000)} | {cell(o, 2000, 32000)} |")
    # pooled statistics of dlog per step with a two-level resampling (orbits, then draw indices)
    md += ["", "## 2. Change of log10 rho_50 per step, over the orbits", "",
           "Interval: 95 % from 2,000 resamplings of the orbits, each with one paired resampling of its 32 draw indices. Sixteen orbits of six families: the interval describes this sample, not a population of orbits.", "",
           "| Step | Orbits with both radii inside | Smaller | Equal | Larger | Median dlog | Mean dlog [95 % interval] | Most negative | Most positive |",
           "|---|---|---|---|---|---|---|---|---|"]
    steps_all = [(hzs[i], hzs[i + 1]) for i in range(len(hzs) - 1)] + [(2000, 8000), (8000, 32000), (2000, 32000)]
    labels_ok = [o["orbit"] for o in orbit_rows]
    pooled = {}
    for ha, hb in steps_all:
        vals = [o[f"dlog_{ha}_{hb}"] for o in orbit_rows]
        d = H.describe(vals)
        means = []
        for _ in range(N_BOOT):
            pick = rng.integers(0, len(labels_ok), len(labels_ok))
            draw = rng.integers(0, N_BOOT)
            v = np.array([boot_d[labels_ok[i]][(ha, hb)][draw] for i in pick])
            means.append(np.nanmean(v) if np.isfinite(v).any() else np.nan)
        lo, hi = np.nanpercentile(means, [2.5, 97.5])
        d["mean_ci95"] = [float(lo), float(hi)]
        pooled[f"{ha}->{hb}"] = d
        md.append(f"| {ha:,} to {hb:,} | {d['n']} | {d['n_negative']} | {d['n_zero']} | {d['n_positive']} | {d['median']:+.4f} | {d['mean']:+.4f} [{lo:+.4f}, {hi:+.4f}] | {d['min']:+.4f} | {d['max']:+.4f} |")
    summ["dlog_over_orbits"] = pooled
    # ratio of successive fourfold changes
    d1 = np.array([o["dlog_2000_8000"] if o["dlog_2000_8000"] is not None else np.nan for o in orbit_rows])
    d2 = np.array([o["dlog_8000_32000"] if o["dlog_8000_32000"] is not None else np.nan for o in orbit_rows])
    okk = np.isfinite(d1) & np.isfinite(d2)
    ratio_means = float(np.mean(d2[okk]) / np.mean(d1[okk])) if okk.any() and np.mean(d1[okk]) != 0 else None
    rb = []
    for _ in range(N_BOOT):
        pick = rng.integers(0, len(labels_ok), len(labels_ok))
        draw = rng.integers(0, N_BOOT)
        a = np.array([boot_d[labels_ok[i]][(2000, 8000)][draw] for i in pick])
        b = np.array([boot_d[labels_ok[i]][(8000, 32000)][draw] for i in pick])
        m = np.isfinite(a) & np.isfinite(b)
        if m.any() and np.mean(a[m]) != 0:
            rb.append(np.mean(b[m]) / np.mean(a[m]))
    rlo, rhi = (float(x) for x in np.percentile(rb, [2.5, 97.5]))
    summ["ratio_mean_dlog_8000_32000_over_2000_8000"] = {"value": ratio_means, "ci95": [rlo, rhi], "n_orbits": int(okk.sum()),
                                                        "n_orbits_second_step_smaller_in_size": int((np.abs(d2[okk]) < np.abs(d1[okk])).sum()),
                                                        "n_orbits_second_step_larger_in_size": int((np.abs(d2[okk]) > np.abs(d1[okk])).sum())}
    md += ["", f"Ratio of the mean change over the second fourfold step (8,000 to 32,000) to the mean change over the first (2,000 to 8,000): "
           f"{ratio_means:+.3f} [95 % interval {rlo:+.3f}, {rhi:+.3f}] on {int(okk.sum())} orbits. The second change is smaller in size than the first for "
           f"{int((np.abs(d2[okk]) < np.abs(d1[okk])).sum())} orbits, larger for {int((np.abs(d2[okk]) > np.abs(d1[okk])).sum())}, equal for {int((np.abs(d2[okk]) == np.abs(d1[okk])).sum())}.", ""]

    md += ["## 3. Neighbours that change label, per doubling of the horizon", "",
           "\"Lost\": regular at the first horizon of the step, not regular at the second. \"Gained\": the reverse. The place of a rung is its distance divided by the orbit's rho_50 at 2,000 periods.", "",
           "| Orbits | Place of the rung | Neighbours | " + " | ".join(f"{hzs[i]:,} to {hzs[i + 1]:,}: regular at first / lost / gained" for i in range(len(hzs) - 1)) + " |",
           "|---|---|---|" + "---|" * (len(hzs) - 1)]
    fl = {}
    for scope in ["all"] + list(H.SETS):
        for z in [zz[0] for zz in ZONES] + ["all rungs"]:
            cells, n = [], 0
            for i in range(len(hzs) - 1):
                c = flip.get((scope, f"{hzs[i]}->{hzs[i + 1]}", z))
                if c is None:
                    cells.append("-")
                    continue
                n = c["n"]
                cells.append(f"{c['regular_at_first']} / {c['lost']} / {c['gained']}")
                fl[f"{scope}|{z}|{hzs[i]}->{hzs[i + 1]}"] = dict(c)
            if n and (scope == "all" or z == "all rungs"):
                md.append(f"| {'all 16' if scope == 'all' else 'set ' + scope} | {z} | {n} | " + " | ".join(cells) + " |")
    summ["flips"] = fl
    summ["flip_kinds"] = {k: dict(v) for k, v in kinds.items()}
    summ["lost_neighbours_regular_again_at_a_later_horizon"] = dict(persist)
    md += ["", "Kinds (label v2 names: chaotic = MEGNO above 3; close = close approach; escape; regular_not_near = orderly by MEGNO but farther than 3 times its linear excursion; unreliable = energy error above 1e-9):", ""]
    for st, c in kinds.items():
        md.append(f"- {st}: " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())))
    md += ["", f"Of the {persist['lost']} losses, {persist['lost_and_regular_again_later']} neighbours were labelled regular again at some later horizon (losses at the last step have no later horizon).", ""]
    # ratio of net losses, fourfold steps, pooled
    def net(scope, ha, hb, z="all rungs"):
        tot = 0
        for i in range(len(hzs) - 1):
            if hzs[i] >= ha and hzs[i + 1] <= hb:
                c = flip.get((scope, f"{hzs[i]}->{hzs[i + 1]}", z), {})
                tot += c.get("lost", 0) - c.get("gained", 0)
        return tot
    n1, n2 = net("all", 2000, 8000), net("all", 8000, 32000)
    qb = []
    per = {lab_: (net(lab_, 2000, 8000), net(lab_, 8000, 32000)) for lab_ in labels_ok}
    for _ in range(N_BOOT):
        pick = rng.integers(0, len(labels_ok), len(labels_ok))
        a = sum(per[labels_ok[i]][0] for i in pick)
        b = sum(per[labels_ok[i]][1] for i in pick)
        if a:
            qb.append(b / a)
    qlo, qhi = (float(x) for x in np.percentile(qb, [2.5, 97.5]))
    summ["net_losses"] = {"2000->8000": n1, "8000->32000": n2, "ratio": n2 / n1 if n1 else None, "ratio_ci95_orbits_resampled": [qlo, qhi],
                          "per_doubling": [net("all", hzs[i], hzs[i + 1]) for i in range(len(hzs) - 1)], "per_orbit_fourfold": per}
    md += [f"Net losses (lost minus gained) over all rungs of the 16 orbits, per doubling from 1,000 to 32,000: {summ['net_losses']['per_doubling']}. "
           f"Over the fourfold steps: {n1} (2,000 to 8,000) and {n2} (8,000 to 32,000); ratio q = {n2 / n1 if n1 else float('nan'):.3f} "
           f"[95 % interval {qlo:.3f}, {qhi:.3f}; orbits resampled].", ""]
    # interior statistic
    c_in = flip.get(("all", "8000->16000", ZONES[0][0]), collections.Counter()), flip.get(("all", "16000->32000", ZONES[0][0]), collections.Counter())
    # neighbours inside 0.5 x rho_50 regular at 8,000 and not regular at 32,000: count directly
    inner = collections.Counter()
    for lab_, o in planned.items():
        if lab_ not in labels_ok:
            continue
        s = o["set"]
        mu, lad = float(tables[s][o["row"]]["mu"]), H.ladder_of(s)
        r50 = next(x for x in orbit_rows if x["orbit"] == lab_)["rho50_2000"]
        for (j, k), r in by[lab_].items():
            z = zone_of(lad[j], r50)
            a, b = H.label_of(r, 8000, mu) == "regular_near", H.label_of(r, 32000, mu) == "regular_near"
            inner[(z, "n")] += 1
            inner[(z, "regular_at_8000")] += a
            inner[(z, "regular_at_8000_not_at_32000")] += a and not b
            inner[(z, "not_at_8000_regular_at_32000")] += (not a) and b
    summ["change_8000_to_32000_by_zone"] = {f"{z}|{k}": v for (z, k), v in inner.items()}
    md += ["Between 8,000 and 32,000 periods, by the place of the rung:", "", "| Place of the rung | Neighbours | Regular at 8,000 | Of these not regular at 32,000 | Share | Not regular at 8,000, regular at 32,000 |", "|---|---|---|---|---|---|"]
    for z in [zz[0] for zz in ZONES]:
        if inner[(z, "n")]:
            a, b = inner[(z, "regular_at_8000")], inner[(z, "regular_at_8000_not_at_32000")]
            md.append(f"| {z} | {inner[(z, 'n')]} | {a} | {b} | {b / a if a else float('nan'):.4f} | {inner[(z, 'not_at_8000_regular_at_32000')]} |")

    # energy and cost
    ea, el = np.asarray(energy_all), np.asarray(energy_alive)
    summ["energy"] = {"n_records": int(len(ea)), "largest_relative_energy_error": float(ea.max()), "n_alive_at_32000": int(len(el)),
                      "alive_at_32000": {"median": float(np.median(el)), "p99": float(np.percentile(el, 99)), "max": float(el.max()),
                                         "n_above_1e-10": int((el > 1e-10).sum()), "n_above_1e-9": int((el > 1e-9).sum())}}
    summ["megno_at_32000"] = {"regular": H.describe([m for la, m in megno_end if la == "regular_near"]),
                              "n_regular_with_megno_above_2.5": int(sum(la == "regular_near" and m > 2.5 for la, m in megno_end)),
                              "n_alive_chaotic": int(sum(la == "chaotic" for la, m in megno_end))}
    tot_cpu = sum(cpu.values())
    summ["cpu"] = {"hours_total_planned_orbits": tot_cpu / 3600, "hours_by_set": {s: v / 3600 for s, v in cpu.items()},
                   "seconds_per_neighbour_that_reaches_32000_mean_by_set": {s: float(np.mean(v)) for s, v in cpu_alive.items()},
                   "orbits_by_set": dict(collections.Counter(o["set"] for o in orbit_rows))}
    md += ["", "## 4. Energy errors and cost", "",
           f"Records: {len(ea):,}; status: " + ", ".join(f"{k} {v}" for k, v in sorted(status.items())) + ". "
           f"Largest relative energy error of any record: {ea.max():.3g}. Of the {len(el):,} neighbours that reach 32,000 periods: median {np.median(el):.3g}, 99 % point {np.percentile(el, 99):.3g}, "
           f"largest {el.max():.3g}; above 1e-10: {(el > 1e-10).sum()}; above 1e-9 (label \"unreliable\", never regular): {(el > 1e-9).sum()}.",
           f"MEGNO at 32,000 periods of the neighbours labelled regular there: median {summ['megno_at_32000']['regular'].get('median', float('nan')):.3f}, largest {summ['megno_at_32000']['regular'].get('max', float('nan')):.3f}; "
           f"{summ['megno_at_32000']['n_regular_with_megno_above_2.5']} lie between 2.5 and the limit 3.", "",
           "| Set | Orbits | CPU hours | CPU seconds per neighbour that reaches 32,000 periods (mean) |", "|---|---|---|---|"]
    for s in H.SETS:
        if s in cpu:
            md.append(f"| {s} | {summ['cpu']['orbits_by_set'].get(s, 0)} | {cpu[s] / 3600:.2f} | {np.mean(cpu_alive[s]) if cpu_alive[s] else float('nan'):.1f} |")
    md.append(f"| all | {len(orbit_rows)} | {tot_cpu / 3600:.2f} | |")
    md.append("")
    H.write_json(H.OUT / "long_summary.json", summ)
    (H.OUT / "long_tables.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
