"""Error-estimate coverage, decide-factor scan, precision need and cost model for the label audit.

    .env/bin/python experiments/010_label_audit/s04_models.py        (after s02_compare.py)

Reads the stage files, same_state/*.jsonl and the catalogue; no integration. Writes
results/010_label_audit/models.json and models.md (pasted into the README).

Conventions. "actual error" of a run = |its margin - published margin| (only for records whose
source publishes multipliers or angles, and only where the published margin is itself resolved:
relative uncertainty of the printed digits below 1e-3). "estimate" = the error the decision rule
uses (rfi.labels.decide_rung0 / decide).
"""
import collections
import json
import math

import numpy as np

import audit_lib as A
from rfi import labels
from s02_compare import fmt, md_table

Q = [0.5, 0.9, 0.99, 1.0]
#: fallback CPU ms per step of the reduced multiprecision system (used only when the stage
#: files hold no multiprecision run at all)
REF_MS = {80: 3.6, 113: 6.8, 160: 15.0, 224: 44.0, 320: 105.0, 448: 240.0}
NEED_BINS = [(-math.inf, 52, "<= 52 (double)"), (52, 80, "52 .. 80"), (80, 113, "80 .. 113"),
             (113, 160, "113 .. 160"), (160, 224, "160 .. 224"), (224, 320, "224 .. 320"),
             (320, math.inf, "> 320")]


def qs(x):
    x = np.asarray(x, dtype=float)
    return [fmt(float(v)) for v in np.quantile(x, Q)] if len(x) else ["-"] * len(Q)


def ladder_cost_ms_per_step(need_bits, ms):
    """Cost per step of the ladder for an orbit whose margin first becomes accurate enough at
    need_bits: every rung up to the first one >= need_bits, plus the next (the confirming one)."""
    L = labels.LADDER[1:]
    k = next((i for i, b in enumerate(L) if b >= need_bits), None)
    if need_bits <= 52:
        return 0.0, 0
    if k is None or k + 1 >= len(L):
        return float("nan"), None
    return sum(ms[b] for b in L[:k + 2]), L[k + 1]


if __name__ == "__main__":
    data = []           # (subset, rec, state, ref)
    same = {}
    for subset in A.SUBSETS:
        state = A.latest_state(subset)
        f = A.OUT / "same_state" / f"{subset}.jsonl"
        if f.exists():
            same.update({json.loads(l)["id"]: json.loads(l)["run"] for l in f.read_text().splitlines() if l.strip()})
        for rec in A.audit_records(subset):
            st = state.get(rec["id"])
            if st is not None and st.get("runs"):
                data.append((subset, rec, st, A.published_reference(rec)))
    T, md = {}, []

    # ---- M1 coverage of the rung-0 error estimate
    t = []
    for subset in A.SUBSETS + ("all",):
        r3, r2, rs, n = [], [], [], 0
        for sub, rec, st, ref in data:
            if (subset != "all" and sub != subset) or ref is None or ref["margin_rel_unc"] > 1e-3:
                continue
            d = A.double_runs(st)
            if len(d) < 3 or not all(x.get("ok", True) for x in d):
                continue
            n += 1
            act = abs(d[-1]["margin"] - ref["margin"])
            r3.append(act / max(labels.decide_rung0(d)[2], 1e-300))
            r2.append(act / max(labels.decide(d[0], d[-1])[2], 1e-300))
            if rec["id"] in same and same[rec["id"]].get("ok", True):
                s_hi = same[rec["id"]]
                rs.append(abs(s_hi["margin"] - ref["margin"]) / max(labels.decide(d[0], s_hi)[2], 1e-300))
        if n:
            for name, r in (("three runs (this version)", r3), ("two runs, second from the moved state", r2),
                            ("two runs from the same state", rs)):
                if r:
                    r = np.array(r)
                    t.append([subset, name, len(r)] + qs(r) + [f"{100 * np.mean(r > 10):.2f} %"])
    T["coverage_rung0"] = t
    md.append("### Rung 0: actual error of the margin divided by the estimate used by the rule\n\n" + md_table(
        ["subset", "runs compared", "records", "median", "90 %", "99 %", "max", "share above 10"], t))

    # coverage against the closure error of the double run (evidence for the closure bound)
    t = []
    for lo, hi in ((0, 1e-12), (1e-12, 1e-9), (1e-9, 1e-6), (1e-6, 1e-3), (1e-3, math.inf)):
        r3, raw3, dec, wrong_sign = [], [], 0, 0
        for sub, rec, st, ref in data:
            if ref is None or ref["margin_rel_unc"] > 1e-3:
                continue
            d = A.double_runs(st)
            if len(d) < 3 or not all(x.get("ok", True) for x in d) or not (lo <= d[-1]["closure"] < hi):
                continue
            act = abs(d[-1]["margin"] - ref["margin"])
            v, m, e, by = labels.decide_rung0(d)
            r3.append(act / max(e, 1e-300))
            ms_ = [x["margin"] for x in d]
            raw3.append(act / max(max(ms_) - min(ms_), 1e-300))
            dec += v != "undecided"
            wrong_sign += (d[-1]["margin"] > 0) != ref["stable"]
        if r3:
            r3, raw3 = np.array(r3), np.array(raw3)
            t.append([f"{lo:g} .. {hi:g}", len(r3), dec, wrong_sign] + qs(r3)[1:] + [f"{100 * np.mean(r3 > 10):.2f} %"]
                     + qs(raw3)[1:] + [f"{100 * np.mean(raw3 > 10):.2f} %"])
    T["coverage_by_closure"] = t
    md.append("### Rung 0: the same ratio against the closure error of the double-precision run (all subsets)\n\n"
              "\"sign wrong\" counts runs whose margin has the wrong sign (whether decided or not); \"unscaled\" uses the "
              "largest pairwise difference without the closure factor.\n\n" + md_table(
                  ["closure error", "records", "decided", "sign wrong", "scaled estimate: 90 %", "99 %", "max", "share above 10",
                   "unscaled: 90 %", "99 %", "max", "share above 10"], t))

    # ---- M2 decide-factor scan
    t = []
    for k in (3, 10, 30, 100):
        dec = wrong = dec2 = wrong2 = total = 0
        for sub, rec, st, ref in data:
            # reference: published sign; the source flag where nothing else is published (at rung 0
            # no decision goes against either)
            ref_stable = ref["stable"] if ref is not None else rec["given"].get("linearly_stable")
            if ref_stable is None:
                continue
            d = A.double_runs(st)
            if len(d) < 3:
                continue
            total += 1
            v = labels.decide_rung0(d, decide_factor=k)[0]
            if v != "undecided":
                dec += 1
                wrong += (v == "stable") != bool(ref_stable)
            v = labels.decide(d[0], d[-1], decide_factor=k)[0]
            if v != "undecided":
                dec2 += 1
                wrong2 += (v == "stable") != bool(ref_stable)
        t.append([k, total, dec, wrong, dec2, wrong2])
    T["factor_scan_rung0"] = t
    md.append("### Rung 0: decide factor scan (all audited records with a reference)\n\n" + md_table(
        ["decide factor", "records", "three runs: decided", "wrong", "two runs (moved state): decided", "wrong"], t))

    # closure bound scan at rung 0
    t = []
    for bound in (1e-12, 1e-9, 1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1, math.inf):
        dec = wrong = 0
        for sub, rec, st, ref in data:
            ref_stable = ref["stable"] if ref is not None else rec["given"].get("linearly_stable")
            d = A.double_runs(st)
            if ref_stable is None or len(d) < 3:
                continue
            v = labels.decide_rung0(d, closure_ok=bound)[0]
            if v != "undecided":
                dec += 1
                wrong += (v == "stable") != bool(ref_stable)
        t.append([f"{bound:g}", dec, wrong])
    T["closure_bound_scan_rung0"] = t
    md.append("### Rung 0: closure bound scan (margin rule; the shortcut keeps its own bound of 1e-9)\n\n" + md_table(
        ["closure bound", "decided", "wrong"], t))

    # multiprecision pairs: actual error of the UPPER run against the estimate, and factor scan
    t, ratios = [], collections.defaultdict(list)
    scan = {k: [0, 0, 0, 0] for k in (3, 10, 30, 100)}       # published: deciding, wrong; flag only: deciding, against flag
    for sub, rec, st, ref in data:
        runs = st["runs"]
        flag = rec["given"].get("linearly_stable")
        for i, run in enumerate(runs):
            if not run.get("prec"):
                continue
            prev = next((r for r in reversed(runs[:i]) if r.get("ok", True)), None)
            if prev is None or not run.get("ok", True):
                continue
            for k in scan:
                v = labels.decide(prev, run, decide_factor=k)[0]
                if v != "undecided" and ref is not None:
                    scan[k][0] += 1
                    scan[k][1] += (v == "stable") != ref["stable"]
                elif v != "undecided" and flag is not None:
                    scan[k][2] += 1
                    scan[k][3] += (v == "stable") != bool(flag)
            if ref is not None and ref["margin_rel_unc"] < 1e-3:
                import mpmath as mp
                with mp.workdps(70):
                    act = abs(mp.mpf(run["margin_str"]) - mp.mpf(ref["margin_str"]))
                    est = labels.decide(prev, run)[2]
                    floor = abs(mp.mpf(ref["margin_str"])) * ref["margin_rel_unc"]
                    if est > 0 and act > 10 * floor:
                        ratios[(prev.get("prec") or 0, run["prec"])].append(float(act / est))
    for key in sorted(ratios):
        r = np.array(ratios[key])
        t.append([f"{key[0] or 'double'} -> {key[1]}", len(r)] + qs(r) + [f"{100 * np.mean(r > 10):.2f} %"])
    T["coverage_mp_pairs"] = t
    md.append("### Multiprecision pairs: actual error of the upper run divided by the estimate\n\n"
              "(only where the actual error is above ten times the uncertainty of the published margin)\n\n"
              + md_table(["pair (bits)", "pairs", "median", "90 %", "99 %", "max", "share above 10"], t))
    T["factor_scan_mp"] = [[k] + v for k, v in scan.items()]
    md.append("### Multiprecision pairs: decide factor scan\n\n" + md_table(
        ["decide factor", "deciding pairs, records with published multipliers or angles", "against the published sign",
         "deciding pairs, records with a source flag only", "against the flag (see section 4)"], T["factor_scan_mp"]))

    # ---- M4 cost: CPU per step by precision, steps per unit T*
    per_step = collections.defaultdict(list)
    per_step_cpu = collections.defaultdict(list)
    step_ratio = collections.defaultdict(list)
    for sub, rec, st, ref in data:
        d = A.double_runs(st)
        n0 = d[-1].get("nsteps") if d else None
        for run in st["runs"]:
            if run.get("prec") and run.get("ok", True) and run.get("nsteps"):
                per_step[run["prec"]].append(1e3 * run["cpu_seconds"] / run["nsteps"])
                per_step_cpu[run["prec"]].append(run["cpu_seconds"])
                if n0:
                    step_ratio[run["prec"]].append(run["nsteps"] / n0)
    t = []
    for P in sorted(per_step):
        x = np.array(per_step[P])
        t.append([P, len(x), f"{np.median(x):.2f}", f"{np.quantile(x, 0.1):.2f}", f"{np.quantile(x, 0.9):.2f}",
                  f"{np.median(step_ratio[P]):.2f}" if step_ratio[P] else "-", f"{x.sum() and sum(per_step_cpu[P]):.0f}"])
    T["cpu_ms_per_step"] = t
    ms = dict(REF_MS)
    if len(per_step) >= 2:
        Ps = np.array(sorted(P for P in per_step if len(per_step[P]) >= 5))
        med = np.array([np.median(per_step[P]) for P in Ps])
        slope, icpt = np.polyfit(np.log(Ps), np.log(med), 1)
        T["cpu_fit"] = {"ms_per_step_at_113_bits": float(math.exp(icpt + slope * math.log(113))), "exponent": float(slope)}
        # measured medians where there are at least 5 runs, the fit elsewhere
        ms = {P: float(math.exp(icpt + slope * math.log(P))) for P in labels.LADDER[1:]}
        ms.update({int(P): float(m_) for P, m_ in zip(Ps, med)})
        T["ms_per_step_used"] = ms
        md.append("### CPU time per integration step of a multiprecision run (reduced system)\n\n"
                  + md_table(["bits", "runs", "CPU ms per step: median", "10 %", "90 %",
                              "steps relative to the double run", "total CPU s"], t)
                  + f"\n\nPower-law fit of the medians: {T['cpu_fit']['ms_per_step_at_113_bits']:.2f} ms x (bits / 113)^"
                    f"{slope:.2f} per step. Used below: "
                  + ", ".join(f"{P} bits {ms[P]:.1f} ms" for P in labels.LADDER[1:]) + ".")
    t = []
    for subset in A.SUBSETS:
        x = np.array([A.double_runs(st)[-1]["nsteps"] / st["tstar"] for sub, rec, st, ref in data
                      if sub == subset and A.double_runs(st) and A.double_runs(st)[-1].get("nsteps")])
        c = np.array([sum(r.get("cpu_seconds", 0) for r in A.double_runs(st)) for sub, rec, st, ref in data if sub == subset])
        if len(x):
            t.append([subset, len(x), f"{np.median(x):.1f}", f"{np.quantile(x, 0.9):.1f}", f"{x.max():.1f}",
                      f"{np.median(c):.2f}", f"{c.sum():.0f}"])
    T["steps_per_tstar"] = t
    md.append("### Integration steps per unit of scale-free period T* (double precision, tolerance 1e-18), and rung-0 CPU time\n\n"
              + md_table(["subset", "records", "steps / T*: median", "90 %", "max", "rung 0 CPU s per record: median",
                          "rung 0 CPU s: total"], t))

    # ---- M3 precision need (model) and its check on the sample
    rows = []
    for sub, rec, st, ref in data:
        if ref is None or ref["margin_rel_unc"] > 1e-3:
            continue
        d = A.double_runs(st)
        okd = bool(d) and all(x.get("ok", True) for x in d)
        if okd:
            e0 = max(abs(d[-1]["margin"] - ref["margin"]), 1e-17 * max(1.0, abs(ref["margin"])))
            need = 52 + math.log2(labels.DECIDE_FACTOR * e0 / abs(ref["margin"]))
        else:
            need = float("nan")
        steps = d[-1].get("nsteps") if okd else None
        dec = next((x[0] for x in st.get("decisions", []) if x[1] in ("stable", "unstable")), None)
        # lower run of the deciding pair
        lower = None
        if dec is not None and dec > 0:
            i = next(i for i, r in enumerate(st["runs"]) if r.get("prec") == labels.LADDER[dec])
            prev = next((r for r in reversed(st["runs"][:i]) if r.get("ok", True)), None)
            lower = (prev.get("prec") or 52) if prev else None
        rows.append({"subset": sub, "id": rec["id"], "need": need, "steps": steps, "tstar": st["tstar"],
                     "pub_margin": ref["margin"], "pub_stable": ref["stable"], "lam": ref["lam_max"],
                     "decided_rung": dec, "lower_bits": lower, "rung": st.get("rung"), "verdict": st["verdict"]})
    T["need_rows"] = len(rows)
    for subset in ("stab971", "all published stable", "all published unstable"):
        sel = [r for r in rows if (r["subset"] == subset if subset == "stab971" else
                                   r["pub_stable"] == (subset == "all published stable"))]
        t = []
        tot_cpu = 0.0
        for lo, hi, name in NEED_BINS:
            s = [r for r in sel if not math.isnan(r["need"]) and lo < r["need"] <= hi]
            steps = sum(r["steps"] for r in s)
            per, top = ladder_cost_ms_per_step((lo + hi) / 2 if math.isfinite(hi) and math.isfinite(lo) else (0 if hi == 52 else 400), ms)
            cpu = steps * per / 1e3 if not math.isnan(per) else float("nan")
            tot_cpu += 0 if math.isnan(cpu) else cpu
            t.append([name, len(s), steps, top if top else ("-" if hi == 52 else "> 448"),
                      f"{cpu / 3600:.1f}" if not math.isnan(cpu) else "not estimated"])
        nf = [r for r in sel if math.isnan(r["need"])]
        t.append(["double run not finite", len(nf), "-", "-", "not estimated"])
        T[f"need_{subset}"] = {"table": t, "total_cpu_hours_estimated": tot_cpu / 3600}
        md.append(f"### Working precision at which the margin becomes decidable: model for every record ({subset})\n\n"
                  "need = 52 + log2(10 x actual double-precision error / |published margin|) bits\n\n" + md_table(
                      ["bits needed", "records", "integration steps (double run)", "ladder goes up to (bits)",
                       "estimated CPU hours for the ladder"], t)
                  + f"\n\nEstimated total: {tot_cpu / 3600:.0f} CPU hours.")

    # precision cap: what a ladder that stops at a given rung decides, and what it costs (model)
    L = list(labels.LADDER[1:])
    for subset in ("stab971", "all records with a published margin"):
        sel = [r for r in rows if not math.isnan(r["need"]) and (subset != "stab971" or r["subset"] == "stab971")]
        nf = sum(1 for r in rows if math.isnan(r["need"]) and (subset != "stab971" or r["subset"] == "stab971"))
        t = []
        n0 = sum(r["need"] <= 52 for r in sel)
        t.append(["double only", n0, f"{100 * n0 / (len(sel) + nf):.0f} %", "0", "-"])
        prev_cost = 0.0
        for ci, cap in enumerate(L):
            lower = 52 if ci == 0 else L[ci - 1]
            decided = sum(r["need"] <= lower for r in sel)
            cost = 0.0
            for r in sel:
                if r["need"] <= 52:
                    continue
                k = next((i for i, bits in enumerate(L) if bits >= r["need"]), len(L) - 1)
                top = min(k + 1, ci)                      # last rung this record runs under the cap
                cost += r["steps"] * sum(ms[bits] for bits in L[:top + 1]) / 1e3
            t.append([f"{cap} bits", decided, f"{100 * decided / (len(sel) + nf):.0f} %", f"{cost / 3600:.1f}",
                      f"{(cost - prev_cost) / 3600:.1f}"])
            prev_cost = cost
        T[f"cap_{subset}"] = t
        md.append(f"### Precision cap: records decided and CPU cost of the whole ladder, model ({subset}; {len(sel) + nf} records, "
                  f"{nf} of them with no finite double-precision run and not counted as decided)\n\n" + md_table(
                      ["ladder stops at", "decided (model)", "share", "CPU hours, cumulative", "CPU hours added by this rung"], t))

    # check of the model on the records that were taken up the ladder and decided there
    t = []
    conf = collections.Counter()
    for r in rows:
        if r["decided_rung"] and r["lower_bits"] and not math.isnan(r["need"]):
            L = [52] + list(labels.LADDER[1:])
            pred = next((b for b in L if b >= r["need"]), None)
            conf[(pred, r["lower_bits"])] += 1
    for (pred, act), n in sorted(conf.items(), key=lambda kv: (kv[0][0] or 999, kv[0][1])):
        t.append([pred if pred else "> 448", act, n])
    T["need_model_check"] = t
    agree = sum(n for (p, a), n in conf.items() if p == a)
    within = sum(n for (p, a), n in conf.items() if p is not None and abs(labels.LADDER.index(p if p != 52 else 0)
                                                                         - labels.LADDER.index(a if a != 52 else 0)) <= 1)
    md.append("### Check of the precision model on the records decided above rung 0\n\n"
              "Predicted lowest adequate rung (from the double-precision error) against the lower run of the pair "
              "that actually decided.\n\n" + md_table(["predicted (bits)", "actual (bits)", "records"], t)
              + f"\n\nSame rung: {agree} of {sum(conf.values())}; within one rung: {within}.")

    # ---- M5 double-precision error against period and instability
    t = []
    edges = [0, 100, 200, 300, 400, 500, 600, 700, 800, 2000]
    for lo, hi in zip(edges[:-1], edges[1:]):
        s = [r for r in rows if r["subset"] == "stab971" and lo <= r["tstar"] < hi]
        if not s:
            continue
        need = np.array([r["need"] for r in s if not math.isnan(r["need"])])
        e0 = np.array([10 ** ((r["need"] - 52) * math.log10(2)) * abs(r["pub_margin"]) / labels.DECIDE_FACTOR
                       for r in s if not math.isnan(r["need"])])
        t.append([f"{lo} .. {hi}", len(s), fmt(float(np.median(e0))), fmt(float(np.quantile(e0, 0.9))),
                  fmt(float(np.median([abs(r["pub_margin"]) for r in s]))),
                  f"{np.median(need):.0f}", f"{np.quantile(need, 0.9):.0f}", f"{need.max():.0f}",
                  sum(r["decided_rung"] == 0 for r in s)])
    T["stab971_by_tstar"] = t
    md.append("### stab971: double-precision error and precision need against the scale-free period\n\n" + md_table(
        ["T*", "records", "double error of the margin: median", "90 %", "published margin: median",
         "bits needed: median", "90 %", "max", "decided in double"], t))

    t = []
    for lo, hi in ((0, 2), (2, 4), (4, 6), (6, 8), (8, 12), (12, 16), (16, 24), (24, 40)):
        s = [(sub, rec, st, ref) for sub, rec, st, ref in data if ref is not None and not ref["stable"]
             and ref["lam_max"] > 1 and lo <= math.log10(ref["lam_max"]) < hi]
        if not s:
            continue
        fin = [all(x.get("ok", True) for x in A.double_runs(st)) for _, _, st, _ in s]
        clo = [A.double_runs(st)[-1]["closure"] for (_, _, st, _), f in zip(s, fin) if f]
        dec0 = sum(st["decisions"][0][1] != "undecided" for _, _, st, _ in s)
        up = [st for _, _, st, _ in s if (st.get("rung") or 0) > 0]
        decs = collections.Counter(next((x[0] for x in st["decisions"] if x[1] != "undecided"), "undecided") for st in up)
        t.append([f"1e{lo} .. 1e{hi}", len(s), len(s) - sum(fin), fmt(float(np.median(clo))) if clo else "-", dec0, len(up),
                  ", ".join(f"{labels.LADDER[k]} bits: {n}" if k != "undecided" else f"undecided: {n}"
                            for k, n in sorted(decs.items(), key=lambda kv: (isinstance(kv[0], str), kv[0]))) or "-"])
    T["unstable_by_multiplier"] = t
    md.append("### Published unstable orbits by largest published multiplier\n\n" + md_table(
        ["largest multiplier", "records", "double run not finite", "double closure error: median", "decided in double",
         "taken above rung 0", "of those, decided with upper run at"], t))

    (A.OUT / "models.json").write_text(json.dumps(T, indent=1, default=str))
    (A.OUT / "models.md").write_text("\n\n".join(md) + "\n")
    print("\n\n".join(md))
