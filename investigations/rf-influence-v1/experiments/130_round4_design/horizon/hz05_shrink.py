"""Experiment 130, scout "horizon", step 5: do the changes shrink, what two assumed laws would
extrapolate, how many orbits a registered statistic needs, and the re-check at another integrator
tolerance. No integration. Reads long_orbits.csv, long_summary.json, long_neighbours.jsonl,
long_recheck_tol.jsonl (if present), inhand_summary.json and inhand_dev_sets.json of the output
folder.

DEVELOPMENT PHASE of round 4. Exploratory.

Two laws are fitted to the mean of log10 rho_50 over the orbits. Neither is a theorem for these
orbits and the measurement cannot choose between them; they are used to show how far an
extrapolation depends on the law that is assumed.
    geometric     the change over each further fourfold step is q times the change over the step
                  before it, q = (mean change 8,000 -> 32,000) / (mean change 2,000 -> 8,000);
                  remaining change after 32,000 periods = (mean change 8,000 -> 32,000) x q / (1 - q),
                  defined when 0 <= q < 1.
    inverse log   rho_50(N) = rho_inf x (1 + c / ln N), the form used for the "dynamic aperture" of
                  accelerators (from memory, not checked against a source; notes/12, section 3.1,
                  cites the model). c is fixed by the mean change 8,000 -> 32,000; remaining change
                  after 32,000 periods = -log10(1 + c / ln 32,000); the change 2,000 -> 8,000 that
                  the law then implies is printed beside the measured one.

Run:  .env/bin/python -B experiments/130_round4_design/horizon/hz05_shrink.py
Writes long_shrink.json and long_shrink.md into results/130_round4_design/horizon/.
"""
from __future__ import annotations

import collections
import csv
import json
import math

import hz_lib as H
from hz_lib import np

N_BOOT = 4000
SEED = 20261228


def geometric(d1, d2):
    if d1 == 0 or d2 / d1 < 0 or d2 / d1 >= 1:
        return None, (d2 / d1 if d1 else None)
    q = d2 / d1
    return d2 * q / (1 - q), q


def inverse_log(d2, n_a=8000.0, n_b=32000.0, n_0=2000.0):
    """c from the change d2 = log10(rho(n_b) / rho(n_a)) <= 0; returns (remaining change after n_b,
    implied change n_0 -> n_a, c)."""
    if d2 >= 0:
        return 0.0, 0.0, 0.0
    r = 10 ** (-d2)                       # rho(n_a) / rho(n_b) > 1
    la, lb = math.log(n_a), math.log(n_b)
    den = 1 / la - r / lb
    if den <= 0:
        return None, None, None            # the law cannot give so large a change with rho_inf > 0
    c = (r - 1) / den
    return -math.log10(1 + c / lb), -math.log10((1 + c / math.log(n_0)) / (1 + c / la)), c


def main():
    print(H.BANNER)
    rng = np.random.default_rng(SEED)
    rows = list(csv.DictReader(open(H.OUT / "long_orbits.csv")))
    hzs = [1000, 2000, 4000, 8000, 16000, 32000]
    n = len(rows)
    d1 = np.array([float(r["dlog_2000_8000"]) for r in rows])
    d2 = np.array([float(r["dlog_8000_32000"]) for r in rows])
    d16 = np.array([float(r["dlog_2000_32000"]) for r in rows])
    lost = np.array([[int(r[f"lost_{hzs[i]}_{hzs[i + 1]}"]) - int(r[f"gained_{hzs[i]}_{hzs[i + 1]}"]) for i in range(5)] for r in rows])
    out = {"status": H.BANNER, "n_orbits": n}
    md = ["# Do the changes shrink, and what would an extrapolation say? (hz05_shrink.py)", "", H.BANNER, ""]

    # ---- 1. net losses per doubling, this run and the measurements in hand
    md += ["## 1. Net losses of regular neighbours per doubling of the horizon (lost minus gained)", "",
           "| Data | Orbits | 1,000 to 2,000 | 2,000 to 4,000 | 4,000 to 8,000 | 8,000 to 16,000 | 16,000 to 32,000 | Ratio of one doubling to the one before (geometric mean over the steps after 2,000) |",
           "|---|---|---|---|---|---|---|---|"]

    def gm_ratio(seq):
        seq = [x for x in seq if x is not None]
        if len(seq) < 2 or seq[0] <= 0 or seq[-1] <= 0:
            return None
        return (seq[-1] / seq[0]) ** (1 / (len(seq) - 1))
    tot = lost.sum(axis=0)
    g = gm_ratio(list(tot[1:]))
    gb = []
    for _ in range(N_BOOT):
        t = lost[rng.integers(0, n, n)].sum(axis=0)
        x = gm_ratio(list(t[1:]))
        if x is not None:
            gb.append(x)
    glo, ghi = (float(x) for x in np.percentile(gb, [2.5, 97.5]))
    out["net_losses_per_doubling_this_run"] = {"counts": [int(x) for x in tot], "ratio_per_doubling_after_2000": g, "ci95_orbits_resampled": [glo, ghi]}
    md.append(f"| this run (16 orbits, six sets, rungs around the fall) | {n} | " + " | ".join(str(int(x)) for x in tot) + f" | {g:.2f} [95 % interval {glo:.2f}, {ghi:.2f}; orbits resampled] |")
    inh = json.loads((H.OUT / "inhand_summary.json").read_text())["second_measurement"]
    for s, name, no in (("D", "round 3, set D, 32 short-horizon orbits, all rungs", 32), ("U", "round 3, set U, 12 in-scope orbits, rungs around the fall", 12)):
        seq = []
        for st in ("1000->2000", "2000->4000", "4000->8000"):
            c = inh[f"flips|{s}|{st}|all zones"]
            seq.append(c["regular_to_not"] - c["not_to_regular"])
        gg = gm_ratio(seq[1:])
        out[f"net_losses_per_doubling_round3_{s}"] = {"counts": seq, "ratio": gg}
        md.append(f"| {name} | {no} | {seq[0]} | {seq[1]} | {seq[2]} | - | - | {gg:.2f} (one ratio) |")
    dev = json.loads((H.OUT / "inhand_dev_sets.json").read_text())["sources"]
    for name, v in dev.items():
        a, b = v["flips 2000->4000"], v["flips 4000->8000"]
        seq = [a["lost"] - a["gained"], b["lost"] - b["gained"]]
        gg = gm_ratio(seq)
        out.setdefault("net_losses_per_doubling_development", {})[name] = {"counts": seq, "ratio": gg}
        md.append(f"| {name} | {v['n_orbits']} | - | {seq[0]} | {seq[1]} | - | - | {'-' if gg is None else f'{gg:.2f} (one ratio)'} |")
    md += ["", "For comparison (arithmetic, no data): if rho_50 followed the inverse-log law rho_inf (1 + c / ln N), the change over one doubling would be "
           f"{math.log(4000) / math.log(16000):.2f} times the change over the doubling before it at N = 4,000 and {math.log(16000) / math.log(64000):.2f} at N = 16,000 (for small c); "
           "a power law in N for the neighbours still to be lost, N^(-g), gives the constant ratio 2^(-g): 0.71 for g = 0.5 and 0.5 for g = 1.", ""]

    # ---- 2. the two fourfold steps and the two extrapolations
    m1, m2, m16 = float(d1.mean()), float(d2.mean()), float(d16.mean())
    ge, q = geometric(m1, m2)
    il, il_back, c = inverse_log(m2)
    bg, bi, bq, btot_g, btot_i = [], [], [], [], []
    for _ in range(N_BOOT):
        idx = rng.integers(0, n, n)
        a, b = float(d1[idx].mean()), float(d2[idx].mean())
        x, qq = geometric(a, b)
        if qq is not None:
            bq.append(qq)
        if x is not None:
            bg.append(x)
            btot_g.append(a + b + x)
        y, _, _ = inverse_log(b)
        if y is not None:
            bi.append(y)
            btot_i.append(a + b + y)
    out["fourfold"] = {"mean_dlog_2000_8000": m1, "mean_dlog_8000_32000": m2, "mean_dlog_2000_32000": m16, "q": q,
                       "q_ci95_orbits_resampled": [float(x) for x in np.percentile(bq, [2.5, 97.5])],
                       "share_of_resamples_with_q_below_1": float(np.mean(np.array(bq) < 1)),
                       "share_of_resamples_in_which_the_geometric_law_is_defined": len(bg) / N_BOOT}
    out["geometric"] = {"remaining_after_32000": ge, "ci95": [float(x) for x in np.percentile(bg, [2.5, 97.5])] if bg else None,
                        "total_from_2000": (m1 + m2 + ge) if ge is not None else None,
                        "total_ci95": [float(x) for x in np.percentile(btot_g, [2.5, 97.5])] if btot_g else None}
    out["inverse_log"] = {"c": c, "remaining_after_32000": il, "ci95": [float(x) for x in np.percentile(bi, [2.5, 97.5])],
                          "implied_change_2000_8000": il_back, "total_from_2000": m1 + m2 + il,
                          "total_ci95": [float(x) for x in np.percentile(btot_i, [2.5, 97.5])]}
    md += ["## 2. The two fourfold steps above the registered horizon, and two extrapolations", "",
           f"Mean over the {n} orbits of the change of log10 rho_50: {m1:+.4f} from 2,000 to 8,000 periods, {m2:+.4f} from 8,000 to 32,000, {m16:+.4f} from 2,000 to 32,000 "
           f"(a factor {10 ** m16:.3f}). Ratio of the second mean to the first: q = {q:.2f} "
           f"[95 % interval {out['fourfold']['q_ci95_orbits_resampled'][0]:.2f}, {out['fourfold']['q_ci95_orbits_resampled'][1]:.2f}; orbits resampled; "
           f"q is below 1 in {100 * out['fourfold']['share_of_resamples_with_q_below_1']:.0f} % of the resamples].", "",
           "| Assumed law | Remaining change of log10 rho_50 after 32,000 periods [95 % interval, orbits resampled] | Total change from 2,000 periods to unlimited time | As a factor on rho_50 at 2,000 | Note |",
           "|---|---|---|---|---|"]
    if ge is not None:
        md.append(f"| geometric, ratio q per fourfold step | {ge:+.3f} [{out['geometric']['ci95'][0]:+.3f}, {out['geometric']['ci95'][1]:+.3f}] | {m1 + m2 + ge:+.3f} [{out['geometric']['total_ci95'][0]:+.3f}, {out['geometric']['total_ci95'][1]:+.3f}] | "
                  f"{10 ** (m1 + m2 + ge):.2f} | defined in {100 * len(bg) / N_BOOT:.0f} % of the resamples (the others have q of 1 or more, or a negative q: no finite limit by this law) |")
    md.append(f"| inverse log, rho_inf (1 + c / ln N), c = {c:.2f} | {il:+.3f} [{out['inverse_log']['ci95'][0]:+.3f}, {out['inverse_log']['ci95'][1]:+.3f}] | {m1 + m2 + il:+.3f} [{out['inverse_log']['total_ci95'][0]:+.3f}, {out['inverse_log']['total_ci95'][1]:+.3f}] | "
              f"{10 ** (m1 + m2 + il):.2f} | the law fitted to the second step implies {il_back:+.4f} for the first step; measured {m1:+.4f} |")
    md += ["", "Both laws pass through the three measured means; they differ by a factor of about "
           f"{(il / ge if ge else float('nan')):.1f} in what they leave for the time after 32,000 periods. Neither number is a measurement.", ""]

    # ---- 3. how many orbits a registered statistic needs
    sd16 = float(d16.std(ddof=1))
    md += ["## 3. Spread over orbits, and what a registered sample would resolve", "",
           f"Standard deviation over the {n} orbits of the change from 2,000 to 32,000 periods: {sd16:.4f} dex; of the two fourfold steps: {d1.std(ddof=1):.4f} and {d2.std(ddof=1):.4f}. "
           f"Per set (orbits: mean change 2,000 to 32,000): " + "; ".join(
               f"{s} {sum(1 for r in rows if r['set'] == s)}: {np.mean([float(r['dlog_2000_32000']) for r in rows if r['set'] == s]):+.4f}" for s in H.SETS) + ".", "",
           "Spread of the ratio q of net losses (8,000 to 32,000 over 2,000 to 8,000), by resampling m orbits from these 16 (an illustration: it assumes that the orbits of a test set are as mixed as these 16):", "",
           "| Orbits m | Median q | Middle 95 % of q over the resamples | Share of resamples with q below 1 |", "|---|---|---|---|"]
    n1 = lost[:, 1] + lost[:, 2]
    n2 = lost[:, 3] + lost[:, 4]
    out["sample_size"] = {"sd_dlog_2000_32000": sd16, "q_by_m": {}}
    for m in (12, 16, 24, 32, 48, 64, 96):
        qs = []
        for _ in range(N_BOOT):
            idx = rng.integers(0, n, m)
            a, b = n1[idx].sum(), n2[idx].sum()
            if a > 0:
                qs.append(b / a)
        lo, mid, hi = (float(x) for x in np.percentile(qs, [2.5, 50, 97.5]))
        out["sample_size"]["q_by_m"][m] = {"median": mid, "ci95": [lo, hi], "share_below_1": float(np.mean(np.array(qs) < 1))}
        md.append(f"| {m} | {mid:.2f} | [{lo:.2f}, {hi:.2f}] | {np.mean(np.array(qs) < 1):.3f} |")
    md.append("")

    # ---- 4. neighbours with an energy error above 1e-9; where and when
    recs = collections.defaultdict(list)
    for r in H.read_jsonl(H.OUT / "long_neighbours.jsonl"):
        recs[r["orbit"]].append(r)
    planned = {o["orbit"] for o in json.loads((H.OUT / "long_plan.json").read_text())["orbits"]}
    en = []
    by_set_energy = collections.defaultdict(list)
    for lab_, rs in recs.items():
        if lab_ not in planned:
            continue
        for r in rs:
            h = r["horizons"]["32000"]
            if h.get("alive"):
                by_set_energy[lab_.split("#")[0]].append(float(h["energy_err"]))
                if h["energy_err"] > 1e-9:
                    first_bad = next((hz for hz in hzs if r["horizons"][str(hz)].get("alive") and (r["horizons"][str(hz)]["megno"] > 3)), None)
                    en.append({"orbit": lab_, "rho_index": r["rho_index"], "k": r["k"], "energy_err_32000": h["energy_err"], "megno_32000": h["megno"],
                               "first_horizon_with_megno_above_3": first_bad,
                               "energy_err_by_horizon": {hz: r["horizons"][str(hz)]["energy_err"] for hz in hzs}})
    out["energy_above_1e-9"] = en
    out["energy_alive_at_32000_by_set"] = {s: {"n": len(v), "median": float(np.median(v)), "max": float(np.max(v))} for s, v in by_set_energy.items()}
    md += ["## 4. Energy errors at 32,000 periods", "",
           "| Set | Neighbours that reach 32,000 periods | Median relative energy error | Largest |", "|---|---|---|---|"]
    for s in H.SETS:
        if s in by_set_energy:
            v = by_set_energy[s]
            md.append(f"| {s} | {len(v)} | {np.median(v):.2e} | {np.max(v):.2e} |")
    md += ["", f"Neighbours with an energy error above 1e-9 at 32,000 periods: {len(en)}. " + " ".join(
        f"{e['orbit']} rung {e['rho_index']} draw {e['k']}: {e['energy_err_32000']:.2e}, MEGNO {e['megno_32000']:.1f}, MEGNO above 3 from {e['first_horizon_with_megno_above_3']} periods on." for e in en), ""]

    # ---- 4b. the whole step 2,000 -> 32,000 by the place of the rung; energy of the regular neighbours; cost outside the plan
    plan = {o["orbit"]: o for o in json.loads((H.OUT / "long_plan.json").read_text())["orbits"]}
    r50 = {r["orbit"]: float(r["rho50_2000"]) for r in rows}
    tabs, zone = {}, collections.defaultdict(collections.Counter)
    e_reg, cpu_out, cpu_in = [], 0.0, 0.0
    for lab_, rs in recs.items():
        if lab_ not in plan:
            cpu_out += sum(r.get("cpu_total", 0.0) for r in rs)
            continue
        s = plan[lab_]["set"]
        if s not in tabs:
            tabs[s] = ({x["row"]: x for x in H.table_rows(s)}, H.ladder_of(s))
        mu, lad = float(tabs[s][0][plan[lab_]["row"]]["mu"]), tabs[s][1]
        for r in rs:
            if int(r["rho_index"]) not in plan[lab_]["rungs"]:
                cpu_out += r.get("cpu_total", 0.0)
                continue
            cpu_in += r.get("cpu_total", 0.0)
            q_ = lad[int(r["rho_index"])] / r50[lab_] / (1.0 + 1e-9)   # a rung that sits on rho_50 belongs to the zone below it
            z = "at most 0.5 x rho_50" if q_ <= 0.5 else ("0.5 to 1 x rho_50" if q_ <= 1 else ("1 to 2 x rho_50" if q_ <= 2 else "above 2 x rho_50"))
            a, b = H.label_of(r, 2000, mu) == "regular_near", H.label_of(r, 32000, mu) == "regular_near"
            for zz in (z, "all rungs"):
                zone[zz]["n"] += 1
                zone[zz]["regular_at_2000"] += a
                zone[zz]["lost"] += a and not b
                zone[zz]["gained"] += (not a) and b
            if b:
                e_reg.append(float(r["horizons"]["32000"]["energy_err"]))
    e_reg = np.asarray(e_reg)
    out["step_2000_32000_by_zone"] = {k: dict(v) for k, v in zone.items()}
    out["energy_of_neighbours_regular_at_32000"] = {"n": int(len(e_reg)), "median": float(np.median(e_reg)), "max": float(e_reg.max()),
                                                    "n_above_1e-10": int((e_reg > 1e-10).sum()), "n_above_1e-11": int((e_reg > 1e-11).sum())}
    out["cpu_hours"] = {"records_of_the_plan": cpu_in / 3600, "cost_check_records_outside_the_plan": cpu_out / 3600}
    md += [f"Of the {len(e_reg):,} neighbours labelled regular at 32,000 periods the largest relative energy error is {e_reg.max():.2e} (limit of the label: 1e-9); "
           f"{int((e_reg > 1e-11).sum())} lie above 1e-11 and {int((e_reg > 1e-10).sum())} above 1e-10.", "",
           "## 4b. The whole step from 2,000 to 32,000 periods, by the place of the rung", "",
           "| Place of the rung (distance over rho_50 at 2,000) | Neighbours | Regular at 2,000 | Of these not regular at 32,000 | Share | Not regular at 2,000, regular at 32,000 |", "|---|---|---|---|---|---|"]
    for z in ("at most 0.5 x rho_50", "0.5 to 1 x rho_50", "1 to 2 x rho_50", "above 2 x rho_50", "all rungs"):
        c_ = zone[z]
        md.append(f"| {z} | {c_['n']} | {c_['regular_at_2000']} | {c_['lost']} | {c_['lost'] / max(1, c_['regular_at_2000']):.4f} | {c_['gained']} |")
    md += ["", f"CPU of the records of the plan: {cpu_in / 3600:.2f} hours; of the cost-check records on orbits that left the plan: {cpu_out / 3600:.3f} hours.", ""]

    # ---- 5. re-check at another tolerance
    p = H.OUT / "long_recheck_tol.jsonl"
    if p.exists():
        tables = {}
        main_by = {(r["orbit"], int(r["rho_index"]), int(r["k"])): r for rs in recs.values() for r in rs}
        cmp_ = collections.Counter()
        changed = []
        for r in H.read_jsonl(p):
            if r.get("status") == "error":
                cmp_["errors"] += 1
                continue
            s, row = r["orbit"].split("#")
            if s not in tables:
                tables[s] = {x["row"]: x for x in H.table_rows(s)}
            mu = float(tables[s][int(row)]["mu"])
            m = main_by.get((r["orbit"], int(r["rho_index"]), int(r["k"])))
            if m is None:
                continue
            cmp_["neighbours"] += 1
            cmp_["cpu_seconds"] += r.get("cpu_total", 0.0)
            for hz in hzs:
                a, b = H.label_of(m, hz, mu), H.label_of(r, hz, mu)
                cmp_[f"compared_{hz}"] += 1
                cmp_[f"regular_changed_{hz}"] += (a == "regular_near") != (b == "regular_near")
                cmp_[f"finer_label_changed_{hz}"] += a != b
                if (a == "regular_near") != (b == "regular_near"):
                    changed.append({"orbit": r["orbit"], "rho_index": r["rho_index"], "k": r["k"], "horizon": hz, "tol_1e-18": a, "tol_1e-15": b,
                                    "megno_1e-18": m["horizons"][str(hz)].get("megno"), "megno_1e-15": r["horizons"][str(hz)].get("megno")})
        out["recheck_tol_1e-15"] = {"counts": {k: (float(v) if isinstance(v, float) else int(v)) for k, v in cmp_.items()}, "changes": changed}
        md += ["## 5. The re-check at integrator tolerance 1e-15 (every neighbour whose draw index is a multiple of 8)", "",
               f"Neighbours run again: {cmp_['neighbours']} (errors: {cmp_['errors']}); CPU {cmp_['cpu_seconds'] / 3600:.2f} hours.", "",
               "| Horizon | Compared | Changes between regular and not regular | Changes of the finer label |", "|---|---|---|---|"]
        for hz in hzs:
            md.append(f"| {hz:,} | {cmp_[f'compared_{hz}']} | {cmp_[f'regular_changed_{hz}']} | {cmp_[f'finer_label_changed_{hz}']} |")
        if changed:
            md += ["", "The changes between regular and not regular:", ""]
            for c_ in changed:
                md.append(f"- {c_['orbit']} rung {c_['rho_index']} draw {c_['k']} at {c_['horizon']:,} periods: {c_['tol_1e-18']} at 1e-18 (MEGNO {c_['megno_1e-18']}), {c_['tol_1e-15']} at 1e-15 (MEGNO {c_['megno_1e-15']})")
        md.append("")
    # ---- 6. check against the stored 8,000-period records of round 3, where an orbit of the plan has them
    chk = []
    for s in sorted({o["set"] for o in plan.values()}):
        long_by = H.neighbours_by_orbit(s, "long")
        if not long_by:
            continue
        trows = {x["row"]: x for x in H.table_rows(s)}
        for lab_, o in plan.items():
            if o["set"] != s:
                continue
            tr = trows[o["row"]]
            mine = {(int(r["rho_index"]), int(r["k"])): r for r in recs[lab_]}
            n_cmp = same = ident = 0
            for x in long_by.get(tr["orbit_id"], []):
                m = mine.get((int(x["rho_index"]), int(x["k"])))
                if m is None:
                    continue
                for hz in (4000, 8000):
                    if str(hz) not in x["horizons"]:
                        continue
                    n_cmp += 1
                    same += H.label_of(x, hz, float(tr["mu"])) == H.label_of(m, hz, float(tr["mu"]))
                    a, b = x["horizons"][str(hz)], m["horizons"][str(hz)]
                    ident += all(a.get(f) == b.get(f) for f in ("alive", "megno", "excursion", "energy_err")) and x["linear"].get(str(hz)) == m["linear"].get(str(hz))
            if n_cmp:
                chk.append({"orbit": lab_, "compared": n_cmp, "labels_equal": same, "indicators_identical": ident})
    out["check_against_round3_8000_period_records"] = chk
    md += ["## 6. Check against the stored 8,000-period records of round 3", "",
           "Where an orbit of the plan was also in a second measurement of round 3, the labels at 4,000 and 8,000 periods of this run (worker without the spectral lines) are compared with the stored records of the frozen worker, neighbour by neighbour:", ""]
    for c_ in chk:
        md.append(f"- {c_['orbit']}: {c_['compared']} comparisons; labels equal {c_['labels_equal']}; MEGNO, excursion, energy error, survival and linear excursion identical to the last digit {c_['indicators_identical']}.")
    if not chk:
        md.append("- no orbit of the plan has such records.")
    md.append("")
    H.write_json(H.OUT / "long_shrink.json", out)
    (H.OUT / "long_shrink.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
