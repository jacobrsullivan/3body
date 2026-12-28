"""Experiment 020, part 3: tables from the study outputs.

    .env/bin/python experiments/020_hill_dev/analyse.py

Reads results/020_hill_dev/study__*.jsonl, hill_check.jsonl, harmonic_removal.json (whatever
exists) and writes results/020_hill_dev/summary.json and results/020_hill_dev/tables.md.
No orbit is integrated here; runtime a few seconds.

Scoring rules (fixed before looking at the scores):
  truth       : the rung-0 label of rfi.labels (monodromy route, two tolerances), used only when
                decided ('stable' / 'unstable') and the closure error is <= 1e-6
  prediction  : 'stable' exactly when the margin of the K-truncated field is > 0 (an overflow
                counts as unstable); the band |margin| <= 1e-6 is counted separately
  K_min       : smallest K of the list from which the prediction equals the truth at every
                larger K of the list ('>64' or '>256' when the largest K is still wrong)
  K_idx       : same with "coefficients within 1e-2 (scaled) of the label's" in place of the
                verdict
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common  # noqa: E402

OUT = common.OUT
KL = [str(k) for k in common.KLIST]
KX = [str(k) for k in common.KLIST + common.KEXT]
CL = [str(p) for p in common.CLOCKS]
ORDER = ["benchmarks", "case2", "case1", "equal695", "fig8sat821", "chor462"]
CENS = 10 ** 6


def fnum(x):
    if x is None:
        return float("nan")
    if isinstance(x, str):
        return float(x)
    return float(x)


def load():
    data = {}
    for sub in ORDER:
        path = OUT / f"study__{sub}.jsonl"
        if path.exists():
            rows = []
            for l in path.read_text().splitlines():
                try:
                    rows.append(json.loads(l))
                except Exception:  # noqa: BLE001  (a line cut short by an interrupted run)
                    pass
            data[sub] = sorted(rows, key=lambda r: r["id"])
    return data


def usable(r):
    lab = r.get("label") or {}
    return (lab.get("verdict") in ("stable", "unstable") and lab.get("closure") is not None
            and lab["closure"] <= 1e-6 and "clocks" in r)


def truth(r):
    return r["label"]["verdict"] == "stable"


def pred_margin(r, p, K):
    ck = r["clocks"].get(p) or {}
    if "K" not in ck:
        return None
    return fnum(ck["K"][K]["m"])


def confusion(rows, p, K, weighted=False):
    tp = fn = tn = fp = 0.0
    nband = nover = n = 0
    for r in rows:
        m = pred_margin(r, p, K)
        if m is None:
            continue
        w = (r.get("weight") or 1.0) if weighted else 1.0
        n += 1
        nband += abs(m) <= 1e-6
        nover += bool(r["clocks"][p]["K"][K]["o"])
        t, s = truth(r), m > 0
        if t and s:
            tp += w
        elif t:
            fn += w
        elif s:
            fp += w
        else:
            tn += w
    pos, neg = tp + fn, tn + fp
    tpr = tp / pos if pos else float("nan")
    tnr = tn / neg if neg else float("nan")
    return {"n": n, "acc": (tp + tn) / (pos + neg) if pos + neg else float("nan"), "tpr": tpr, "tnr": tnr,
            "ba": 0.5 * (tpr + tnr) if pos and neg else float("nan"),
            "tp": tp, "fn": fn, "tn": tn, "fp": fp, "band": int(nband), "overflow": int(nover)}


def k_min(r, p, klist):
    """Smallest K from which the verdict stays correct; CENS if the last K is wrong."""
    t = truth(r)
    ok = []
    for K in klist:
        m = pred_margin(r, p, K)
        if m is None:
            return None
        ok.append((m > 0) == t)
    if not ok[-1]:
        return CENS
    i = len(ok) - 1
    while i > 0 and ok[i - 1]:
        i -= 1
    return int(klist[i])


def k_idx(r, p, klist, eps=1e-2):
    ref = np.asarray(r["label"]["coeffs"], dtype=float)
    ok = []
    for K in klist:
        ck = r["clocks"].get(p) or {}
        if "K" not in ck:
            return None
        e = ck["K"][K]
        if e["o"] or e["c"] is None or any(c is None for c in e["c"]):
            ok.append(False)
            continue
        ok.append(bool(np.max(np.abs(np.asarray(e["c"], dtype=float) - ref) / (1 + np.abs(ref))) <= eps))
    if not ok[-1]:
        return CENS
    i = len(ok) - 1
    while i > 0 and ok[i - 1]:
        i -= 1
    return int(klist[i])


def k_dom(r, p):
    """Index (>= 1) of the largest harmonic of the table among k <= 64."""
    nr = (r["clocks"].get(p) or {}).get("norms")
    return float(1 + int(np.argmax(nr[1:]))) if nr else float("nan")


def k_pow(r, p, share=0.9):
    """Smallest K such that harmonics 1..K hold `share` of the oscillating power stored (k <= 64);
    nan when the stored tail is still large (last stored harmonic above 1e-3 of the largest)."""
    nr = (r["clocks"].get(p) or {}).get("norms")
    if not nr:
        return float("nan")
    pw = np.asarray(nr[1:]) ** 2
    if nr[-1] > 1e-3 * max(nr[1:]):
        return float("nan")
    return float(1 + int(np.searchsorted(np.cumsum(pw) / pw.sum(), share)))


def spearman(x, y):
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    good = np.isfinite(x) & np.isfinite(y)
    if good.sum() < 8:
        return float("nan")
    from scipy.stats import spearmanr
    return float(spearmanr(x[good], y[good]).statistic)


def auc(score, positive):
    """Probability that a random positive has a higher score than a random negative."""
    score, positive = np.asarray(score, dtype=float), np.asarray(positive, dtype=bool)
    good = np.isfinite(score)
    score, positive = score[good], positive[good]
    npos, nneg = positive.sum(), (~positive).sum()
    if npos < 10 or nneg < 10:
        return float("nan")
    from scipy.stats import rankdata
    rk = rankdata(score)
    return float((rk[positive].sum() - npos * (npos + 1) / 2) / (npos * nneg))


def q(v, qs=(0.1, 0.5, 0.9)):
    v = np.asarray([x for x in v if x is not None and np.isfinite(x)], dtype=float)
    return [float(np.quantile(v, a)) for a in qs] if len(v) else [float("nan")] * len(qs)


def fmt(x, nd=3):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "n/a"
    return f"{x:.{nd}f}"


def kfmt(k):
    return "n/a" if k is None else (">max" if k >= CENS else str(k))


def main():
    data = load()
    S = {"subsets": {}}
    md = []
    A = md.append

    # ------------------------------------------------------------------ inventory and labels
    A("## T0. Orbits studied and reference labels (monodromy route, double precision)\n")
    A("| subset | orbits run | label stable | label unstable | undecided or error | closure > 1e-6 | used | catalogue flag differs from label |")
    A("|---|---|---|---|---|---|---|---|")
    use = {}
    for sub, rows in data.items():
        lab = [(r.get("label") or {}).get("verdict", "error") for r in rows]
        clo = [((r.get("label") or {}).get("closure") or np.inf) for r in rows]
        u = [r for r in rows if usable(r)]
        use[sub] = u
        diff = sum(1 for r in u if r.get("given_stable") is not None and bool(r["given_stable"]) != truth(r))
        nflag = sum(1 for r in u if r.get("given_stable") is not None)
        S["subsets"][sub] = {"n": len(rows), "stable": lab.count("stable"), "unstable": lab.count("unstable"),
                             "undecided": len(rows) - lab.count("stable") - lab.count("unstable"),
                             "closure_gt_1e-6": int(sum(c > 1e-6 for c in clo)), "used": len(u),
                             "flag_differs": diff, "flag_available": nflag,
                             "seconds_median": float(np.median([r.get("seconds", np.nan) for r in rows]))}
        s = S["subsets"][sub]
        A(f"| {sub} | {s['n']} | {s['stable']} | {s['unstable']} | {s['undecided']} | {s['closure_gt_1e-6']} | "
          f"{s['used']} | {diff} of {nflag} |")
    A("")

    rl = OUT / "relabel.jsonl"
    if rl.exists():
        relab = {}
        for l in rl.read_text().splitlines():
            if l.strip():
                r = json.loads(l)
                relab[r["id"]] = r
        shas = sorted({r["labels_sha256"] for r in relab.values()})
        A("## T0b. Labels of the study against a re-labelling with one stated version of rfi.labels\n")
        A("rfi.labels was being revised while the study ran. `relabel.jsonl` holds rung-0 labels of the same orbits "
          f"computed afterwards with rfi/labels.py of SHA-256 `{', '.join(shas)}`. `used` = decided with closure <= 1e-6.\n")
        A("| subset | orbits | used in both, same verdict | used in both, different verdict | used in one only | unused in both | largest relative margin difference (used in both) |")
        A("|---|---|---|---|---|---|---|")
        S["relabel"] = {"labels_sha256": shas, "subsets": {}}
        for sub, rows in data.items():
            same = diff = one = none = 0
            mdiff = 0.0
            for r in rows:
                n = relab.get(r["id"])
                if n is None:
                    continue
                u_old = usable(r)
                u_new = n["verdict"] in ("stable", "unstable") and n.get("closure") is not None and n["closure"] <= 1e-6
                if u_old and u_new:
                    if r["label"]["verdict"] == n["verdict"]:
                        same += 1
                    else:
                        diff += 1
                    mdiff = max(mdiff, abs(r["label"]["margin"] - n["margin"]) / (1e-300 + abs(n["margin"])))
                elif u_old or u_new:
                    one += 1
                else:
                    none += 1
            S["relabel"]["subsets"][sub] = {"same": same, "different": diff, "one_only": one, "unused_both": none, "max_rel_margin_diff": mdiff}
            A(f"| {sub} | {len(rows)} | {same} | {diff} | {one} | {none} | {mdiff:.1e} |")
        A("")

    # ------------------------------------------------------------------ (a) accuracy vs K
    A("## Ta. Verdict of the exact Floquet problem of the K-truncated field against the label\n")
    A("Each cell: balanced accuracy (accuracy). `tpr` = share of label-stable orbits predicted stable. "
      "K = 0 is the time-averaged field. Columns right of 64 are supplementary.\n")
    S["accuracy"] = {}
    for sub, u in use.items():
        if not u:
            continue
        ns = sum(truth(r) for r in u)
        maj = max(ns, len(u) - ns) / len(u)
        A(f"**{sub}** (used {len(u)}: {ns} stable, {len(u) - ns} unstable; majority-class accuracy {maj:.3f}, "
          f"balanced accuracy of any constant rule 0.5)\n")
        A("| clock p | " + " | ".join(f"K={k}" for k in KX) + " |")
        A("|---|" + "---|" * len(KX))
        S["accuracy"][sub] = {"n": len(u), "n_stable": int(ns), "majority": maj, "clocks": {}}
        for p in CL:
            cells, tprs = [], []
            S["accuracy"][sub]["clocks"][p] = {}
            for K in KX:
                c = confusion(u, p, K)
                S["accuracy"][sub]["clocks"][p][K] = c
                cells.append(f"{fmt(c['ba'])} ({fmt(c['acc'])})")
                tprs.append(fmt(c["tpr"], 2))
            A(f"| {p} | " + " | ".join(cells) + " |")
            A(f"| {p} tpr | " + " | ".join(tprs) + " |")
        if sub == "case2":
            A("")
            A("case2 re-weighted to the whole family (stratum weights): balanced accuracy (accuracy)\n")
            A("| clock p | " + " | ".join(f"K={k}" for k in KX) + " |")
            A("|---|" + "---|" * len(KX))
            S["accuracy"][sub]["weighted"] = {}
            for p in CL:
                cells = []
                S["accuracy"][sub]["weighted"][p] = {}
                for K in KX:
                    c = confusion(u, p, K, weighted=True)
                    S["accuracy"][sub]["weighted"][p][K] = c
                    cells.append(f"{fmt(c['ba'])} ({fmt(c['acc'])})")
                A(f"| {p} | " + " | ".join(cells) + " |")
        A("")

    # case2 by margin stratum (clock 1.5 and plain)
    if "case2" in use:
        A("**case2 by margin stratum**: share of orbits with the correct verdict\n")
        edges = common.CASE2_STRATA
        for p in ("0.0", "1.5"):
            A(f"clock p = {p}\n")
            A("| margin stratum | n | " + " | ".join(f"K={k}" for k in KX) + " |")
            A("|---|---|" + "---|" * len(KX))
            for s in range(len(edges) - 1):
                grp = [r for r in use["case2"] if r.get("stratum") == s]
                if not grp:
                    continue
                cells = []
                for K in KX:
                    ok = [(pred_margin(r, p, K) > 0) == truth(r) for r in grp if pred_margin(r, p, K) is not None]
                    cells.append(fmt(float(np.mean(ok)), 2) if ok else "n/a")
                A(f"| ({edges[s]:g}, {edges[s + 1]:g}] | {len(grp)} | " + " | ".join(cells) + " |")
            A("")

    # long orbits by scale-free period
    A("## Th. Long equal-mass orbits by scale-free length (where double precision and K <= 256 stop)\n")
    A("`n8` = T |E|^1.5 / 9.2377, the period in units of the figure-eight's period at the same energy (the raw period "
      "is not scale-free, and these catalogues list some orbits at more than one scale). `decided`: label decided in "
      "double precision with closure <= 1e-6. `flag differs`: catalogue flag against our label (flag used for "
      "comparison only). `stable -> stable at K`: label-stable orbits predicted stable by the K-truncated field, "
      "clock 1.5. `overflow at K=64`: share of used orbits whose K = 64 field has a multiplier beyond e^600.\n")
    A("| subset | n8 | orbits run | decided | label stable | flag differs | stable -> stable at K=64 | at K=256 | K_min of the stable ones (10/50/90 %, clock 1.5) | K_min / n8, median | overflow at K=64 | median H_path | median H_tidal (1.5) |")
    A("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    S["long_orbits"] = {}
    bins = [(0, 2), (2, 8), (8, 16), (16, 32), (32, 1e9)]

    def n8(r):
        return fnum(r.get("T_star")) / 9.2377

    for sub in ("fig8sat821", "chor462", "equal695"):
        if sub not in data:
            continue
        for lo, hi in bins:
            rows = [r for r in data[sub] if lo < n8(r) <= hi]
            if not rows:
                continue
            u = [r for r in rows if usable(r) and "K" in (r["clocks"].get("1.5") or {})]
            st = [r for r in u if truth(r)]
            diff = sum(1 for r in u if r.get("given_stable") is not None and bool(r["given_stable"]) != truth(r))
            s64 = sum(pred_margin(r, "1.5", "64") > 0 for r in st)
            s256 = sum(pred_margin(r, "1.5", "256") > 0 for r in st)
            km = np.array([k_min(r, "1.5", KX) for r in st], dtype=float)
            kmi = np.where(km >= CENS, np.inf, km)
            qs = [np.quantile(kmi, x, method="lower") for x in (0.1, 0.5, 0.9)] if len(st) else []
            ratio = [k / n8(r) for k, r in zip(km, st) if k < CENS]
            ov = np.mean([bool(r["clocks"]["1.5"]["K"]["64"]["o"]) for r in u]) if u else float("nan")
            hp = [fnum(r["clocks"]["0.0"].get("H_path")) for r in u if "0.0" in r["clocks"]]
            hp = [h for h in hp if h >= 0]
            ht = [fnum(r["clocks"]["1.5"].get("H_tidal")) for r in u]
            ht = [h for h in ht if h >= 0]
            d = {"n": len(rows), "decided": len(u), "stable": len(st), "flag_differs": diff, "stable_at_64": int(s64),
                 "stable_at_256": int(s256), "kmin_q": [float(x) for x in qs],
                 "kmin_per_n8_median": float(np.median(ratio)) if ratio else None, "overflow_64": float(ov),
                 "H_path_median": float(np.median(hp)) if hp else None, "H_tidal_median": float(np.median(ht)) if ht else None}
            S["long_orbits"][f"{sub}|{lo}-{hi}"] = d
            A(f"| {sub} | ({lo}, {hi if hi < 1e9 else 'inf'}] | {len(rows)} | {len(u)} | {len(st)} | {diff} | "
              f"{s64} of {len(st)} | {s256} of {len(st)} | "
              + (", ".join("inf" if not np.isfinite(x) else f"{x:.0f}" for x in qs) if len(st) else "n/a")
              + f" | {fmt(d['kmin_per_n8_median'], 1)} | {fmt(float(ov), 2)} | "
              f"{fmt(d['H_path_median'], 0)} | {fmt(d['H_tidal_median'], 0)} |")
    A("")
    A("Label-stable orbits of these three subsets with K_min <= 256 (clock 1.5), one line per distinct orbit "
      "(records with the same scale-free period and margin are the same orbit at another scale or in another list):\n")
    A("| scale-free length n8 | label margin | records | K_min p=0 | p=1 | p=1.5 | K_min(1.5) / n8 | H_path | H_tidal (1.5) | k_dom (1.5) |")
    A("|---|---|---|---|---|---|---|---|---|---|")
    seen = {}
    for sub in ("fig8sat821", "chor462", "equal695"):
        for r in use.get(sub, []):
            if truth(r) and (k_min(r, "1.5", KX) or CENS) < CENS:
                key = (round(n8(r), 2), f"{r['label']['margin']:.2e}")
                seen.setdefault(key, []).append(r)
    S["long_stable_measurable"] = []
    for key in sorted(seen):
        r = seen[key][0]
        km = {p: k_min(r, p, KX) for p in CL}
        S["long_stable_measurable"].append({"n8": key[0], "margin": r["label"]["margin"], "records": [x["id"] for x in seen[key]],
                                            "kmin": km})
        A(f"| {key[0]:.2f} | {r['label']['margin']:+.1e} | {len(seen[key])} | " + " | ".join(kfmt(km[p]).replace('>max', '>256') for p in CL)
          + f" | {km['1.5'] / key[0]:.1f} | {r['clocks']['0.0'].get('H_path')} | {r['clocks']['1.5'].get('H_tidal')} | {k_dom(r, '1.5'):.0f} |")
    nst = sum(1 for sub in ("fig8sat821", "chor462", "equal695") for r in use.get(sub, []) if truth(r))
    ncen = sum(1 for sub in ("fig8sat821", "chor462", "equal695") for r in use.get(sub, [])
               if truth(r) and (k_min(r, "1.5", KX) or CENS) >= CENS)
    S["long_stable_counts"] = {"label_stable_records": nst, "kmin_gt_256": ncen}
    A("")
    A(f"Of the {nst} label-stable records in these subsets, {ncen} still have the wrong verdict at K = 256 (clock 1.5); "
      "their scale-free lengths are "
      + ", ".join(f"{x:.1f}" for x in sorted(n8(r) for sub in ("fig8sat821", "chor462", "equal695") for r in use.get(sub, [])
                                              if truth(r) and (k_min(r, "1.5", KX) or CENS) >= CENS)) + ".\n")

    # software check at the largest K
    A("## Tsw. Software check (not a prediction): largest K against the label\n")
    A("| subset | clock p | orbits | verdict equal at K=256 | coefficient error <= 1e-6 (scaled) at K=256 | "
      "table converged (aliasing <= 1e-9) |")
    A("|---|---|---|---|---|---|")
    S["software_check"] = {}
    for sub, u in use.items():
        for p in CL:
            rows = [r for r in u if pred_margin(r, p, "256") is not None]
            if not rows:
                continue
            eq = sum((pred_margin(r, p, "256") > 0) == truth(r) for r in rows)
            ki = sum(1 for r in rows if (k_idx(r, p, ["256"], 1e-6) or CENS) < CENS)
            conv = sum(bool(r["clocks"][p].get("table_converged")) for r in rows)
            S["software_check"][f"{sub}|{p}"] = {"n": len(rows), "verdict_equal": eq, "coeff_1e-6": ki, "table_converged": conv}
            A(f"| {sub} | {p} | {len(rows)} | {eq} | {ki} | {conv} |")
    A("")

    # ------------------------------------------------------------------ (b) K_min
    A("## Tb. K_min (smallest K from which the verdict stays correct) and the orbit's own content\n")
    A("Quantiles are 10 %, 50 %, 90 %. `>64` / `>256` = still wrong at the largest K of the list. "
      "`H_path`: harmonics the orbit's path needs for 1e-6 (rotating frame, plain time). "
      "`H_tidal`: the same for the tidal table in the clock used.\n")
    A("| subset | class | clock p | n | K_min <= 4 | <= 16 | <= 64 | <= 256 | K_min quantiles (list to 256; censored = inf) | H_path quantiles | H_tidal quantiles |")
    A("|---|---|---|---|---|---|---|---|---|---|---|")
    S["kmin"] = {}
    per_orbit = []
    for sub, u in use.items():
        for cls in ("stable", "unstable"):
            grp = [r for r in u if r["label"]["verdict"] == cls]
            if not grp:
                continue
            for p in CL:
                km64 = [k_min(r, p, KL) for r in grp]
                km = [k_min(r, p, KX) for r in grp]
                good = [(a, b) for a, b in zip(km64, km) if a is not None]
                if not good:
                    continue
                a64 = np.array([g[0] for g in good], dtype=float)
                a = np.array([g[1] for g in good], dtype=float)
                a_inf = np.where(a >= CENS, np.inf, a)
                hp = [r["clocks"]["0.0"].get("H_path") for r in grp if "K" in (r["clocks"].get(p) or {})]
                ht = [r["clocks"][p].get("H_tidal") for r in grp if "K" in (r["clocks"].get(p) or {})]
                hp = [np.nan if (h is None or h < 0) else h for h in hp]
                ht = [np.nan if (h is None or h < 0) else h for h in ht]
                qs = [np.quantile(a_inf, x, method="lower") for x in (0.1, 0.5, 0.9)]
                key = f"{sub}|{cls}|{p}"
                S["kmin"][key] = {"n": len(good), "le4": int((a64 <= 4).sum()), "le16": int((a64 <= 16).sum()),
                                  "le64": int((a64 <= 64).sum()), "le256": int((a <= 256).sum()),
                                  "quantiles": [float(x) for x in qs], "H_path_q": q(hp), "H_tidal_q": q(ht)}
                A(f"| {sub} | {cls} | {p} | {len(good)} | {int((a64 <= 4).sum())} | {int((a64 <= 16).sum())} | "
                  f"{int((a64 <= 64).sum())} | {int((a <= 256).sum())} | "
                  + ", ".join("inf" if not np.isfinite(x) else f"{x:.0f}" for x in qs) + " | "
                  + ", ".join(fmt(x, 0) for x in q(hp)) + " | " + ", ".join(fmt(x, 0) for x in q(ht)) + " |")
    A("")

    A("**K_min against descriptors that do not use the answer** (label-stable orbits; Spearman rank "
      "correlation; censored K_min ranked last). Ratio columns use orbits with K_min <= 256 only.\n")
    A("| subset | clock p | n | rho(K_min, H_path) | rho(K_min, H_tidal) | rho(K_min, closest approach) | rho(K_min, scale-free period) | K_min / H_path quantiles | K_min / H_tidal quantiles | K_idx(1e-2) / H_tidal quantiles |")
    A("|---|---|---|---|---|---|---|---|---|---|")
    S["kmin_descriptors"] = {}
    for sub, u in use.items():
        grp = [r for r in u if truth(r)]
        for p in CL:
            rows = [r for r in grp if k_min(r, p, KX) is not None]
            if len(rows) < 8:
                continue
            km = np.array([k_min(r, p, KX) for r in rows], dtype=float)
            ki = np.array([k_idx(r, p, KX) for r in rows], dtype=float)
            hp = np.array([fnum(r["clocks"]["0.0"].get("H_path")) for r in rows])
            ht = np.array([fnum(r["clocks"][p].get("H_tidal")) for r in rows])
            hp[hp < 0], ht[ht < 0] = np.nan, np.nan
            rm = np.array([fnum(r.get("rmin_hat")) for r in rows])
            ts = np.array([fnum(r.get("T_star_mass")) for r in rows])
            unc = km < CENS
            unci = ki < CENS
            d = {"n": len(rows), "rho_Hpath": spearman(km, hp), "rho_Htidal": spearman(km, ht),
                 "rho_rmin": spearman(km, rm), "rho_Tstar": spearman(km, ts),
                 "ratio_Hpath_q": q(km[unc] / hp[unc]), "ratio_Htidal_q": q(km[unc] / ht[unc]),
                 "kidx_ratio_Htidal_q": q(ki[unci] / ht[unci]), "n_uncensored": int(unc.sum())}
            S["kmin_descriptors"][f"{sub}|{p}"] = d
            A(f"| {sub} | {p} | {len(rows)} | {fmt(d['rho_Hpath'], 2)} | {fmt(d['rho_Htidal'], 2)} | "
              f"{fmt(d['rho_rmin'], 2)} | {fmt(d['rho_Tstar'], 2)} | "
              + ", ".join(fmt(x, 2) for x in d["ratio_Hpath_q"]) + " | "
              + ", ".join(fmt(x, 2) for x in d["ratio_Htidal_q"]) + " | "
              + ", ".join(fmt(x, 2) for x in d["kidx_ratio_Htidal_q"]) + " |")
    A("")

    A("**K_min against the main rhythm of the table** (label-stable orbits). `k_dom`: index of the largest "
      "harmonic (k >= 1) of the table in the clock used; `K_90`: smallest K holding 90 % of the oscillating power "
      "(only where the table has decayed by k = 64). Quantiles 10 / 50 / 90 % over orbits with K_min <= 256.\n")
    A("| subset | clock p | n | k_dom quantiles | rho(K_min, k_dom) | K_min / k_dom quantiles | n with K_90 | K_min / K_90 quantiles | share with K_min <= K_90 | share with K_min <= 2 K_90 |")
    A("|---|---|---|---|---|---|---|---|---|---|")
    S["kmin_rhythm"] = {}
    for sub, u in use.items():
        grp = [r for r in u if truth(r)]
        for p in CL:
            rows = [r for r in grp if k_min(r, p, KX) is not None]
            if len(rows) < 5:
                continue
            km = np.array([k_min(r, p, KX) for r in rows], dtype=float)
            kd = np.array([k_dom(r, p) for r in rows])
            k9 = np.array([k_pow(r, p) for r in rows])
            unc = km < CENS
            g9 = unc & np.isfinite(k9)
            d = {"n": len(rows), "k_dom_q": q(kd), "rho": spearman(km, kd), "ratio_kdom_q": q(km[unc] / kd[unc]),
                 "n_K90": int(g9.sum()), "ratio_K90_q": q(km[g9] / k9[g9]),
                 "share_le_K90": float(np.mean(km[g9] <= k9[g9])) if g9.any() else float("nan"),
                 "share_le_2K90": float(np.mean(km[g9] <= 2 * k9[g9])) if g9.any() else float("nan")}
            S["kmin_rhythm"][f"{sub}|{p}"] = d
            A(f"| {sub} | {p} | {len(rows)} | " + ", ".join(fmt(x, 0) for x in d["k_dom_q"]) + f" | {fmt(d['rho'], 2)} | "
              + ", ".join(fmt(x, 2) for x in d["ratio_kdom_q"]) + f" | {d['n_K90']} | "
              + ", ".join(fmt(x, 2) for x in d["ratio_K90_q"]) + f" | {fmt(d['share_le_K90'], 2)} | {fmt(d['share_le_2K90'], 2)} |")
    A("")

    for sub, u in use.items():
        for r in u:
            row = {"id": r["id"], "subset": sub, "stable": truth(r), "margin": r["label"]["margin"],
                   "T_star_mass": r.get("T_star_mass"), "rmin_hat": r.get("rmin_hat"), "period": r["period"],
                   "H_path": r["clocks"]["0.0"].get("H_path")}
            for p in CL:
                row[f"kmin_p{p}"] = k_min(r, p, KX)
                row[f"kidx_p{p}"] = k_idx(r, p, KX)
                row[f"H_tidal_p{p}"] = (r["clocks"].get(p) or {}).get("H_tidal")
                row[f"k_dom_p{p}"] = k_dom(r, p)
                row[f"K_90_p{p}"] = k_pow(r, p)
            per_orbit.append(row)
    (OUT / "per_orbit_kmin.json").write_text(json.dumps(per_orbit))

    # ------------------------------------------------------------------ relative rule
    A("## Trel. A relative rule: read K = c x K_90 harmonics (K_90 from the table itself, clock 1.5)\n")
    A("The K used is the smallest K of the list (to 256) that is >= c K_90, so the rule is slightly favoured by the "
      "rounding. Orbits whose table has not decayed by k = 64 have no K_90 and are left out (column `no K_90`). "
      "This is not the fixed-K hypothesis: the amount read grows with the orbit's own content.\n")
    A("| subset | orbits (stable) | no K_90 | c | median K used | balanced accuracy | accuracy | stable predicted stable | unstable predicted unstable |")
    A("|---|---|---|---|---|---|---|---|---|")
    S["relative_rule"] = {}
    kx_int = [int(k) for k in KX]
    for sub, u in use.items():
        rows = [r for r in u if "K" in (r["clocks"].get("1.5") or {})]
        have = [r for r in rows if np.isfinite(k_pow(r, "1.5"))]
        if len(have) < 5:
            continue
        for c in (0.5, 1.0, 1.5, 2.0, 3.0):
            tp = fn = tn = fp = 0
            used = []
            for r in have:
                want = c * k_pow(r, "1.5")
                K = next((k for k in kx_int if k >= want), kx_int[-1])
                used.append(K)
                st, t = pred_margin(r, "1.5", str(K)) > 0, truth(r)
                tp += t and st
                fn += t and not st
                tn += (not t) and (not st)
                fp += (not t) and st
            tpr = tp / (tp + fn) if tp + fn else float("nan")
            tnr = tn / (tn + fp) if tn + fp else float("nan")
            d = {"n": len(have), "n_stable": int(tp + fn), "no_K90": len(rows) - len(have), "median_K": float(np.median(used)),
                 "ba": 0.5 * (tpr + tnr), "acc": (tp + tn) / len(have), "tpr": tpr, "tnr": tnr}
            S["relative_rule"][f"{sub}|{c}"] = d
            A(f"| {sub} | {len(have)} ({int(tp + fn)}) | {d['no_K90']} | {c} | {d['median_K']:.0f} | {fmt(d['ba'])} | {fmt(d['acc'])} | "
              f"{fmt(tpr)} | {fmt(tnr)} |")
    A("")

    # ------------------------------------------------------------------ (c) clock
    A("## Tc. Gain from the clock (label-stable orbits, K list to 256)\n")
    A("| subset | n | median K_min p=0 | p=1 | p=1.5 | orbits with K_min(1.5) < K_min(0) | equal | greater | median K_idx(1e-2) p=0 | p=1 | p=1.5 |")
    A("|---|---|---|---|---|---|---|---|---|---|---|")
    S["clock"] = {}
    for sub, u in use.items():
        grp = [r for r in u if truth(r) and all(k_min(r, p, KX) is not None for p in CL)]
        if len(grp) < 3:
            continue
        km = {p: np.array([k_min(r, p, KX) for r in grp], dtype=float) for p in CL}
        ki = {p: np.array([k_idx(r, p, KX) for r in grp], dtype=float) for p in CL}
        med = {p: float(np.quantile(km[p], 0.5, method="lower")) for p in CL}
        medi = {p: float(np.quantile(ki[p], 0.5, method="lower")) for p in CL}
        lt, eq, gt = int((km["1.5"] < km["0.0"]).sum()), int((km["1.5"] == km["0.0"]).sum()), int((km["1.5"] > km["0.0"]).sum())
        S["clock"][sub] = {"n": len(grp), "median_kmin": med, "median_kidx": medi, "lt": lt, "eq": eq, "gt": gt}
        A(f"| {sub} | {len(grp)} | " + " | ".join(kfmt(int(med[p])) for p in CL) + f" | {lt} | {eq} | {gt} | "
          + " | ".join(kfmt(int(medi[p])) for p in CL) + " |")
    A("")

    # ------------------------------------------------------------------ (d) census of K = 0
    A("## Td. Census of the time-averaged field (K = 0 entry, centre of mass removed)\n")
    A("From results/020_hill_dev/census.jsonl: G_0 = (gG)_0 / g_0 of the clock-1.5 table, which equals the plain-time "
      "average and is sampled well even at close approaches. Eigenvalues scaled by (T / 2 pi)^2; positive = repelling. "
      "Four in-plane eigenvalues per orbit. Last column: largest scaled difference from the plain-time table of the "
      "study, over the orbits whose plain-time table converged.\n")
    A("| subset | orbits | repelling directions: 4 / 3 / 2 / 1 / 0 | smallest eigenvalue: min, median | largest: median, max | trace > 0 | K = 0 verdict unstable (study) | K = 0 largest Re(mu) T: min, median | clock table converged | agreement with plain-time table |")
    A("|---|---|---|---|---|---|---|---|---|---|")
    S["census"] = {}
    cpath = OUT / "census.jsonl"
    crow = [json.loads(l) for l in cpath.read_text().splitlines() if l.strip()] if cpath.exists() else []
    for sub, rows in data.items():
        cs = [r for r in crow if r["subset"] == sub and "error" not in r]
        if not cs:
            continue
        plain = {r["id"]: r for r in rows if r.get("census")}
        nrep = np.array([r["n_repelling"] for r in cs])
        lo = np.array([r["eigs_scaled"][0] for r in cs])
        hi = np.array([r["eigs_scaled"][-1] for r in cs])
        tr = np.array([r["trace_scaled"] for r in cs])
        mre = np.array([r["K0_max_re_T"] for r in cs])
        k0 = [fnum(r["clocks"]["1.5"]["K"]["0"]["m"]) < 0 for r in rows if "K" in (r.get("clocks", {}).get("1.5") or {})]
        dif = [float(np.max(np.abs(np.array(r["eigs_scaled"]) - np.array(plain[r["id"]]["census"]["G0_eigs_scaled"]))
                            / (1 + np.abs(np.array(r["eigs_scaled"])))))
               for r in cs if r["id"] in plain and plain[r["id"]]["clocks"]["0.0"].get("table_converged")]
        S["census"][sub] = {"n": len(cs), "n_repelling_counts": {str(k): int((nrep == k).sum()) for k in (4, 3, 2, 1, 0)},
                            "min_eig_min": float(lo.min()), "min_eig_median": float(np.median(lo)),
                            "max_eig_median": float(np.median(hi)), "max_eig_max": float(hi.max()),
                            "trace_positive": int((tr > 0).sum()), "K0_unstable": int(sum(k0)), "K0_n": len(k0),
                            "K0_max_re_T_min": float(mre.min()), "K0_max_re_T_median": float(np.median(mre)),
                            "clock_table_converged": int(sum(bool(r["table_converged"]) for r in cs)),
                            "plain_compared": len(dif), "plain_max_diff": max(dif) if dif else None}
        A(f"| {sub} | {len(cs)} | " + " / ".join(str(int((nrep == k).sum())) for k in (4, 3, 2, 1, 0))
          + f" | {lo.min():.4g}, {np.median(lo):.4g} | {np.median(hi):.4g}, {hi.max():.4g} | {int((tr > 0).sum())} | "
          f"{sum(k0)} of {len(k0)} | {mre.min():.3f}, {np.median(mre):.3f} | {S['census'][sub]['clock_table_converged']} | "
          + (f"{max(dif):.0e} over {len(dif)}" if dif else "n/a") + " |")
    A("")

    A("**Does a one-number summary of the low harmonics separate label-stable from label-unstable orbits?** "
      "AUC = probability that a random stable orbit has the larger value (0.5 = no separation; values far "
      "below 0.5 separate with the sign reversed). Unweighted, per subset; 42 summaries are scanned, so the "
      "best of them is optimistic.\n")
    feats = {}

    def add(name, fn):
        feats[name] = fn

    add("G0 trace x (T/2pi)^2", lambda r: r["census"]["G0_trace"] * (r["period"] / (2 * np.pi)) ** 2)
    add("G0 smallest eigenvalue (scaled)", lambda r: r["census"]["G0_eigs_scaled"][0])
    add("G0 second eigenvalue (scaled)", lambda r: r["census"]["G0_eigs_scaled"][1])
    add("G0 largest eigenvalue (scaled)", lambda r: r["census"]["G0_eigs_scaled"][-1])
    add("G0 anisotropy (largest / trace)", lambda r: r["census"]["G0_eigs"][-1] / r["census"]["G0_trace"])
    add("K=0 largest Re(mu) T", lambda r: r["census"]["K0_max_re_T"])
    for k in (1, 2, 3, 4, 6, 8):
        add(f"|G_{k}| / |G_0| (plain time)", lambda r, k=k: r["clocks"]["0.0"]["norms"][k] / r["clocks"]["0.0"]["norms"][0])
        add(f"|(gG)_{k}| / |(gG)_0| (clock 1.5)", lambda r, k=k: r["clocks"]["1.5"]["norms"][k] / r["clocks"]["1.5"]["norms"][0])
    add("sum_{k=1..4} |G_k| / |G_0| (plain time)", lambda r: sum(r["clocks"]["0.0"]["norms"][1:5]) / r["clocks"]["0.0"]["norms"][0])
    add("sum_{k=1..8} |G_k| / |G_0| (plain time)", lambda r: sum(r["clocks"]["0.0"]["norms"][1:9]) / r["clocks"]["0.0"]["norms"][0])
    add("|g_1| / g_0 (clock 1.5)", lambda r: r["clocks"]["1.5"]["gnorms"][1] / r["clocks"]["1.5"]["gnorms"][0])
    add("|g_2| / g_0 (clock 1.5)", lambda r: r["clocks"]["1.5"]["gnorms"][2] / r["clocks"]["1.5"]["gnorms"][0])
    for K in ("1", "2", "3", "4", "8"):
        add(f"margin of the K={K} field (plain time)", lambda r, K=K: max(fnum(r["clocks"]["0.0"]["K"][K]["m"]), -1e300))
        add(f"margin of the K={K} field (clock 1.5)", lambda r, K=K: max(fnum(r["clocks"]["1.5"]["K"][K]["m"]), -1e300))
    add("H_path (plain time)", lambda r: fnum(r["clocks"]["0.0"]["H_path"]))
    add("H_tidal (plain time)", lambda r: fnum(r["clocks"]["0.0"]["H_tidal"]))
    add("H_tidal (clock 1.5)", lambda r: fnum(r["clocks"]["1.5"]["H_tidal"]))
    add("k_dom, largest harmonic of the table (plain time)", lambda r: k_dom(r, "0.0"))
    add("k_dom (clock 1.5)", lambda r: k_dom(r, "1.5"))
    add("closest approach (scale-free)", lambda r: fnum(r.get("rmin_hat")))
    add("scale-free period", lambda r: fnum(r.get("T_star_mass")))
    subs_auc = [s for s in use if sum(truth(r) for r in use[s]) >= 10 and sum(not truth(r) for r in use[s]) >= 10]
    S["auc"] = {s: {} for s in subs_auc}
    if subs_auc:
        A("| summary | " + " | ".join(subs_auc) + " |")
        A("|---|" + "---|" * len(subs_auc))
        for name, fn in feats.items():
            cells = []
            for s in subs_auc:
                vals, pos = [], []
                for r in use[s]:
                    try:
                        v = fn(r)
                    except Exception:  # noqa: BLE001
                        v = np.nan
                    vals.append(v)
                    pos.append(truth(r))
                a = auc(vals, pos)
                S["auc"][s][name] = a
                cells.append(fmt(a, 3))
            A(f"| {name} | " + " | ".join(cells) + " |")
        A("")
        A("Best separation per subset (largest |AUC - 0.5|): "
          + "; ".join(f"{s}: {max(S['auc'][s].items(), key=lambda kv: abs((kv[1] if np.isfinite(kv[1]) else 0.5) - 0.5))[0]} "
                      f"(AUC {max(S['auc'][s].values(), key=lambda v: abs((v if np.isfinite(v) else 0.5) - 0.5)):.3f})"
                      for s in subs_auc) + "\n")

    # ------------------------------------------------------------------ baselines on case2
    if "case2" in use and len(use["case2"]) > 200:
        from sklearn.ensemble import GradientBoostingClassifier
        from sklearn.model_selection import StratifiedKFold, cross_val_predict
        from sklearn.neighbors import KNeighborsClassifier
        u = use["case2"]
        y = np.array([truth(r) for r in u])
        w = np.array([r.get("weight") or 1.0 for r in u])
        Xm = np.array([[r["masses"][0], r["masses"][1]] for r in u])
        Xd = np.array([[r["masses"][0], r["masses"][1], r["period"], fnum(r.get("T_star_mass")), fnum(r.get("rmin_hat")),
                        r["energy"], r["Lz"], fnum(r["clocks"]["0.0"].get("H_path"))] for u_ in [u] for r in u_])
        cv = StratifiedKFold(5, shuffle=True, random_state=common.SEED)

        def score(pred):
            tpr, tnr = np.mean(pred[y]), np.mean(~pred[~y])
            wt, wn = np.sum(w[y] * pred[y]) / np.sum(w[y]), np.sum(w[~y] * ~pred[~y]) / np.sum(w[~y])
            return {"ba": float((tpr + tnr) / 2), "acc": float(np.mean(pred == y)), "ba_weighted": float((wt + wn) / 2),
                    "acc_weighted": float(np.sum(w * (pred == y)) / np.sum(w))}

        base = {"majority class": score(np.full(len(y), bool(np.sum(w[y]) > np.sum(w[~y]))))}
        base["nearest neighbour in the mass plane (k = 1), 5-fold"] = score(
            cross_val_predict(KNeighborsClassifier(1), Xm, y, cv=cv).astype(bool))
        base["5 nearest neighbours in the mass plane, 5-fold"] = score(
            cross_val_predict(KNeighborsClassifier(5), Xm, y, cv=cv).astype(bool))
        base["boosted trees on masses only, 5-fold"] = score(
            cross_val_predict(GradientBoostingClassifier(random_state=0), Xm, y, cv=cv).astype(bool))
        base["boosted trees on masses, period, scale-free period, closest approach, energy, L, H_path, 5-fold"] = score(
            cross_val_predict(GradientBoostingClassifier(random_state=0), Xd, y, cv=cv).astype(bool))
        S["baselines_case2"] = base
        A("## Tbase. Baselines on the case2 sample (random 5-fold split inside one mass family: optimistic for the baselines)\n")
        A("| rule | balanced accuracy | accuracy | balanced accuracy, re-weighted | accuracy, re-weighted |")
        A("|---|---|---|---|---|")
        for name, d in base.items():
            A(f"| {name} | {d['ba']:.3f} | {d['acc']:.3f} | {d['ba_weighted']:.3f} | {d['acc_weighted']:.3f} |")
        for K in ("4", "8", "16", "32", "64"):
            c, cw = confusion(u, "1.5", K), confusion(u, "1.5", K, weighted=True)
            A(f"| for comparison: K = {K} truncated field, clock 1.5 | {c['ba']:.3f} | {c['acc']:.3f} | {cw['ba']:.3f} | {cw['acc']:.3f} |")
        A("")

    # ------------------------------------------------------------------ Hill matrix: N is numerics
    hc = OUT / "hill_check.jsonl"
    if hc.exists():
        rows = [json.loads(l) for l in hc.read_text().splitlines() if l.strip()]
        A("## Tn. Hill matrix size N against the N -> infinity limit (direct integration of the same K-truncated field)\n")
        import collections
        cnt = collections.Counter(r["subset"] for r in rows)
        A(f"{len(rows)} orbits (" + ", ".join(f"{v} {k}" for k, v in cnt.items()) + "), clocks p = 0 and 1.5. "
          "`converged` = the N-ladder's own stopping rule (coefficients change by <= 1e-9 between successive N) "
          "was met by N = 122. `agree` = at the stopping N the coefficients are within 1e-7 (scaled) of the direct route. "
          "Overflowing cases (both routes report a multiplier beyond e^600) count as agreeing.\n")
        A("| clock p | K | cases | converged | N at stop: median, max | agree with direct route | same verdict | largest |weight defect| at stop | not converged but verdict equal |")
        A("|---|---|---|---|---|---|---|---|---|")
        S["hill_check"] = {}
        for p in ("0.0", "1.5"):
            for K in ("0", "2", "4", "8", "16", "32", "64", "all"):
                cases = [r["clocks"][p]["K"][K] for r in rows if K in r["clocks"][p]["K"]]
                last = [c["rows"][-1] for c in cases]
                conv = [l["dN"] is not None and fnum(l["dN"]) <= 1e-9 for l in last]
                agree = [fnum(l["to_ode"]) <= 1e-7 for l in last]
                same = [l["verdict"] == c["ode_verdict"] for l, c in zip(last, cases)]
                Ns = [l["N"] for l, cv in zip(last, conv) if cv]
                wd = max(abs(fnum(l["weight_defect"])) for l, cv in zip(last, conv) if cv) if any(conv) else float("nan")
                ncv = sum(1 for cv, sm in zip(conv, same) if (not cv) and sm)
                S["hill_check"][f"{p}|{K}"] = {"cases": len(cases), "converged": int(sum(conv)), "agree": int(sum(a and c for a, c in zip(agree, conv))),
                                               "same_verdict": int(sum(same)), "N_median": float(np.median(Ns)) if Ns else None,
                                               "N_max": int(max(Ns)) if Ns else None, "max_weight_defect": wd}
                A(f"| {p} | {K} | {len(cases)} | {sum(conv)} | {fmt(float(np.median(Ns)), 0) if Ns else 'n/a'}, {max(Ns) if Ns else 'n/a'} | "
                  f"{sum(a and c for a, c in zip(agree, conv))} of {sum(conv)} | {sum(same)} | {wd:.1e} | {ncv} of {len(cases) - sum(conv)} |")
        A("")
        # the eigenvector-spread diagnostic at N = 36
        tw_ok, tw_bad = [], []
        for r in rows:
            for p in ("0.0", "1.5"):
                for K, c in r["clocks"][p]["K"].items():
                    for row in c["rows"]:
                        if "tail_weight" in row and np.isfinite(fnum(row["to_ode"])):
                            (tw_ok if fnum(row["to_ode"]) <= 1e-7 else tw_bad).append(fnum(row["tail_weight"]))
        if tw_ok and tw_bad:
            S["hill_check"]["tail_weight_N36"] = {"converged_q": q(tw_ok), "unconverged_q": q(tw_bad),
                                                  "n_converged": len(tw_ok), "n_unconverged": len(tw_bad)}
            A(f"Eigenvector spread at N = 36 (share of a windowed eigenvector's weight in the outer fifth of the "
              f"harmonics, largest over the window): 10/50/90 % quantiles "
              f"{', '.join(f'{x:.1e}' for x in q(tw_ok))} for the {len(tw_ok)} cases within 1e-7 of the direct route, "
              f"{', '.join(f'{x:.1e}' for x in q(tw_bad))} for the {len(tw_bad)} cases that are not.\n")

    # ------------------------------------------------------------------ (e) harmonic removal
    hr = OUT / "harmonic_removal.json"
    if hr.exists():
        rows = json.loads(hr.read_text())
        A("## Te. Removing one harmonic (pair +j, -j) from the complete table (K_ref = 256)\n")
        A("`flips`: harmonics whose removal changes the verdict. `change`: scaled change of the characteristic "
          "coefficients against the complete field.\n")
        A("| orbit | label margin | clock p | complete field vs label (scaled) | flips verdict when removed (j <= 40) | largest j with change > 1e-2 | largest j with change > 1e-6 | three most damaging j (change) |")
        A("|---|---|---|---|---|---|---|---|")
        S["harmonic_removal"] = {}
        for r in rows:
            for p, ck in r["clocks"].items():
                full_stable = fnum(ck["full_margin"]) > 0
                flips = [x["j"] for x in ck["removed"] if (fnum(x["margin"]) > 0) != full_stable]
                ch = [(x["j"], fnum(x["change"])) for x in ck["removed"]]
                big = [j for j, c in ch if c > 1e-2]
                sm = [j for j, c in ch if c > 1e-6]
                top = sorted(ch, key=lambda t: -t[1])[:3]
                S["harmonic_removal"][f"{r['id']}|{p}"] = {"flips": flips, "max_j_1e-2": max(big) if big else None,
                                                           "max_j_1e-6": max(sm) if sm else None, "top": top,
                                                           "full_vs_ref": ck["full_vs_ref"]}
                rng = (f"{len(flips)} harmonics: " + ",".join(map(str, flips))) if flips else "none"
                A(f"| {r['id'].replace('liliao_large:roadmap_', '').replace('bench-', '')} | {r['ref_margin']:+.1e} | {p} | "
                  f"{ck['full_vs_ref']:.0e} | {rng} | {max(big) if big else 'none'} | {max(sm) if sm else 'none'} | "
                  + ", ".join(f"{j} ({c:.1e})" for j, c in top) + " |")
        A("")

    # ------------------------------------------------------------------ symmetry sector (oracle diagnostic)
    ss = OUT / "symmetry_sector.jsonl"
    if ss.exists():
        rows = [json.loads(l) for l in ss.read_text().splitlines() if l.strip()]
        A("## Ts. Diagnostic with the true answer (not a candidate): which sector fails below K_min?\n")
        A("Label-stable orbits. `blind K_min`: the rule of this experiment. `oracle K_gen`: smallest K from which the two "
          "index pairs closest to the true ones are elliptic on their own, the other two pairs being ignored. "
          "`last wrong K`: the largest K of the list at which the blind verdict is wrong.\n")
        A("| subset | clock p | orbits | median blind K_min | median oracle K_gen | orbits with K_gen < K_min | at the last wrong K: genuine pair already elliptic | genuine pair error there (median) | symmetry pair distance from 2 there (median) |")
        A("|---|---|---|---|---|---|---|---|---|")
        S["symmetry_sector"] = {}
        klist = [str(k) for k in common.KLIST + common.KEXT]
        for sub in ("benchmarks", "case2", "case1"):
            grp = [r for r in rows if r["subset"] == sub]
            if not grp:
                continue
            for p in ("0.0", "1.5"):
                kb, kg, gen_ok, gerr, sdef = [], [], [], [], []
                for r in grp:
                    ck = r["clocks"][p]
                    okb = [bool(ck[K]["blind_stable"]) for K in klist]
                    okg = [bool(ck[K].get("genuine_stable", False)) for K in klist]

                    def first_stay(ok):
                        if not ok[-1]:
                            return CENS
                        i = len(ok) - 1
                        while i > 0 and ok[i - 1]:
                            i -= 1
                        return int(klist[i])
                    kb.append(first_stay(okb))
                    kg.append(first_stay(okg))
                    wrong = [i for i, o in enumerate(okb) if not o]
                    if wrong:
                        e = ck[klist[wrong[-1]]]
                        if not e.get("overflow"):
                            gen_ok.append(bool(e["genuine_stable"]))
                            gerr.append(e["genuine_err"])
                            sdef.append(e["sym_defect"])
                kb, kg = np.array(kb, dtype=float), np.array(kg, dtype=float)
                d = {"n": len(grp), "median_blind": float(np.quantile(kb, 0.5, method="lower")),
                     "median_oracle": float(np.quantile(kg, 0.5, method="lower")), "n_oracle_lower": int((kg < kb).sum()),
                     "n_oracle_equal": int((kg == kb).sum()), "n_oracle_higher": int((kg > kb).sum()),
                     "last_wrong_genuine_ok": int(sum(gen_ok)), "last_wrong_n": len(gen_ok),
                     "last_wrong_genuine_err_median": float(np.median(gerr)) if gerr else None,
                     "last_wrong_sym_defect_median": float(np.median(sdef)) if sdef else None}
                S["symmetry_sector"][f"{sub}|{p}"] = d
                A(f"| {sub} | {p} | {len(grp)} | {kfmt(int(d['median_blind']))} | {kfmt(int(d['median_oracle']))} | "
                  f"{d['n_oracle_lower']} (equal {d['n_oracle_equal']}, higher {d['n_oracle_higher']}) | "
                  f"{d['last_wrong_genuine_ok']} of {d['last_wrong_n']} | {fmt(d['last_wrong_genuine_err_median'], 3)} | "
                  f"{fmt(d['last_wrong_sym_defect_median'], 3)} |")
        A("")

    # ------------------------------------------------------------------ frame choice
    fc = OUT / "frame_choice.jsonl"
    if fc.exists():
        rows = [json.loads(l) for l in fc.read_text().splitlines() if l.strip()]
        rows = [r for r in rows if r["label"].get("verdict") in ("stable", "unstable")]
        A("## Tf. Choice of rotating frame, w_n = (theta + 2 pi n) / T (clock 1.5, K list to 64)\n")
        A("`auto`: for each orbit the frame with the smallest H_tidal (a rule that does not use the answer; ties to the smaller |n|).\n")
        A("| subset | frame n | orbits (stable) | median H_tidal | correct at K=8 | K=16 | K=24 | K=32 | median K_min of the stable ones |")
        A("|---|---|---|---|---|---|---|---|---|")
        S["frame_choice"] = {}
        frames = sorted(rows[0]["frames"], key=int)

        def kmin_frame(r, fr):
            t = r["label"]["verdict"] == "stable"
            ok = [(fnum(fr["K"][K]["m"]) > 0) == t for K in KL]
            if not ok[-1]:
                return CENS
            i = len(ok) - 1
            while i > 0 and ok[i - 1]:
                i -= 1
            return int(KL[i])

        for sub in ("benchmarks", "case2", "case1"):
            grp = [r for r in rows if r["subset"] == sub]
            if not grp:
                continue
            nst = sum(r["label"]["verdict"] == "stable" for r in grp)
            for n in frames + ["auto"]:
                def pick(r):
                    if n != "auto":
                        return r["frames"][n]
                    best = min(frames, key=lambda f: (r["frames"][f]["H_tidal"] if r["frames"][f]["H_tidal"] >= 0 else 10 ** 9, abs(int(f))))
                    return r["frames"][best]
                acc = {K: float(np.mean([(fnum(pick(r)["K"][K]["m"]) > 0) == (r["label"]["verdict"] == "stable") for r in grp]))
                       for K in ("8", "16", "24", "32")}
                km = [kmin_frame(r, pick(r)) for r in grp if r["label"]["verdict"] == "stable"]
                med = float(np.quantile(km, 0.5, method="lower")) if km else float("nan")
                ht = float(np.median([pick(r)["H_tidal"] for r in grp]))
                S["frame_choice"][f"{sub}|{n}"] = {"n": len(grp), "n_stable": nst, "H_tidal_median": ht, "acc": acc, "kmin_median": med}
                A(f"| {sub} | {n} | {len(grp)} ({nst}) | {ht:.0f} | " + " | ".join(fmt(acc[K], 2) for K in ("8", "16", "24", "32"))
                  + f" | {kfmt(int(med)) if np.isfinite(med) else 'n/a'} |")
        A("")

    (OUT / "summary.json").write_text(json.dumps(S, indent=1, default=float))
    (OUT / "tables.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
