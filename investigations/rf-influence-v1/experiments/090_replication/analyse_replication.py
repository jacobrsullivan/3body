"""Experiment 090, step (c): analysis of the replication sets (reads stage outputs only;
integrates nothing).

    nice -n 10 .env/bin/python experiments/090_replication/analyse_replication.py
    ... --sets R3            only these sets
    ... --allow-partial      also analyse a set of which only some orbits have all their
                             neighbours (marked PROVISIONAL; it never enters the overall rule)

For each set whose outputs are complete (set.json complete; every orbit of the set has its
9 x 16 neighbour results and none has status "error"):
  * rho_50 with censoring codes (lockbox_lib.label_thresholds / summarise_orbit / rho50_coded)
    at the final horizon, under the primary label and with the departure bound off; the primary
    label at the mid horizon is given beside them;
  * Spearman rank correlation of each of S0..S5 with rho_50 (censored values placed at smallest
    rho / 3 and largest rho x 3, i.e. as ties, as in experiment 080);
  * the differences S4 - S0, S2 - S0, S3 - S0 with 95 % percentile bootstrap intervals over the
    orbits of the set (2,000 replicates, seed 20261224, analyse_lockbox.boot with the orbits of
    a set as one resampling group: a replication set has no sampling strata);
  * the censored share and the verdict of the bar: "uninformative" with fewer than 30 orbits or
    more than one third censored; otherwise "met" when S4 - S0 >= 0.10 and the lower end of its
    interval is above 0; otherwise "not met". The bar is read under the primary label;
  * the overall rule of the specification: "replicated" when the bar is met on R1 and on at
    least one of R2 and R3 and no set shows a difference whose 95 % upper bound is below 0.

Writes OUT_ROOT/analysis/: summary.json (every number), tables.md, orbit_table_<SET>.csv,
fig_<SET>.png (S4 and S0 against rho_50, log axes, primary label), and prints the verdicts.
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import math
import pathlib
import sys
import time

sys.dont_write_bytecode = True      # no bytecode cache beside this folder's or the frozen files
import replication_lib as rl  # noqa: E402
from replication_lib import ROOT, pl, nb

import numpy as np  # noqa: E402

import analyse_lockbox as al  # noqa: E402  (frozen; boot, spearman, fmt, md_table, strict JSON)

SHORT = al.SCORE_SHORT
VARIANTS = (("primary", "final"), ("departure_off", "final"), ("primary", "mid"))
VTEXT = {("primary", "final"): "primary label (regular and near, no drift test, departure bound 10), final horizon",
         ("departure_off", "final"): "departure bound off, final horizon",
         ("primary", "mid"): "primary label, mid horizon"}


def sci(x):
    """Small numbers (closure and energy errors) in scientific notation."""
    return "-" if x is None else f"{x:.1e}"


def g3(x):
    """Three significant digits (scores and rho_50 span many decades)."""
    return "-" if x is None else f"{x:.3g}"


def vkey(v):
    return f"{v[0]}@{v[1]}"


# ---------------------------------------------------------------------------------------------
# loading one set
# ---------------------------------------------------------------------------------------------
def load_set(out, cfg):
    """State and orbits of one set folder. state: 'not prepared', 'prepared', 'partial', 'complete'."""
    res = {"dir": str(out), "state": "not prepared"}
    if not (out / "set.json").exists():
        return res, []
    sset = json.loads((out / "set.json").read_text())
    res.update({"state": "prepared", "set_complete": sset["complete"], "n_want": sset["n_want"],
                "n_selected": sset["n_selected"], "set": sset})
    neigh = collections.defaultdict(list)
    for r in pl.read_jsonl(out / "neighbours.jsonl"):
        neigh[r["orbit"]].append(r)
    expect = rl.expected_neighbours(cfg)
    orbs = []
    for s in sset["selected"]:
        rs = neigh.get(s["id"], [])
        o = dict(s)
        o["n_results"], o["n_expected"] = len(rs), expect
        o["n_error"] = int(sum(r.get("status") == "error" for r in rs))
        o["usable"] = bool(len(rs) == expect and o["n_error"] == 0)
        if o["usable"]:
            o["o3"] = {}
            for v in VARIANTS:
                thr = pl.label_thresholds(cfg, v[0])
                h = s["n_periods"] if v[1] == "final" else s["mid"]
                summ = pl.summarise_orbit(rs, h, thr, cfg)
                r50, code = pl.rho50_coded(summ, cfg)
                summ["rho50_value"], summ["rho50_code"] = r50, code
                o["o3"][vkey(v)] = summ
            o["max_energy_err"] = float(max(r.get("energy_err", 0.0) for r in rs))
            o["cpu_seconds"] = float(sum(r.get("cpu_integrate", 0.0) + r.get("cpu_indicators", 0.0) for r in rs))
            o["status_counts"] = dict(collections.Counter(r.get("status") for r in rs))
        orbs.append(o)
    n_use = sum(o["usable"] for o in orbs)
    res["n_usable"] = n_use
    res["n_with_any_result"] = int(sum(o["n_results"] > 0 for o in orbs))
    whole = bool(sset["complete"] or sset.get("exhausted"))     # exhausted: every eligible orbit was walked
    res["fewer_orbits_than_specified"] = bool(sset["n_selected"] < sset["n_want"])
    if whole and n_use == sset["n_selected"] and n_use > 0:
        res["state"] = "complete"
    elif n_use > 0:
        res["state"] = "partial"
    return res, orbs


# ---------------------------------------------------------------------------------------------
# the graded analysis of one set under one label and horizon
# ---------------------------------------------------------------------------------------------
def graded(name, orbs, v, rcfg):
    an, bar = rcfg["analysis"], rcfg["analysis"]["bar"]
    acfg = {"bootstrap_seed": an["bootstrap_seed"], "bootstrap_n": an["bootstrap_n"], "interval": an["interval"]}
    rows = [{"id": o["id"], "scores": o["scores"], "rho50": o["o3"][vkey(v)]["rho50_value"],
             "code": o["o3"][vkey(v)]["rho50_code"]} for o in orbs if o["usable"]]
    n = len(rows)
    codes = collections.Counter(r["code"] for r in rows)
    cens = (n - codes.get(0, 0)) / n if n else None
    res = {"set": name, "variant": vkey(v), "text": VTEXT[v], "n": n, "rho50_inside_ladder": codes.get(0, 0),
           "rho50_below_ladder": codes.get(-1, 0), "rho50_above_ladder": codes.get(1, 0), "censored_share": cens}
    unin = []
    if n < bar["min_orbits"]:
        unin.append(f"fewer than {bar['min_orbits']} orbits ({n})")
    if cens is not None and cens > bar["max_censored_share"]:
        unin.append(f"more than one third with a censored rho_50 ({n - codes.get(0, 0)} of {n})")
    if n < 4:
        res["verdict"] = {"verdict": "uninformative", "uninformative_because": unin or ["fewer than 4 orbits"]}
        return res
    y = np.array([r["rho50"] for r in rows], dtype=float)
    names = list(an["graded_scores"])
    S = {k: np.array([np.nan if r["scores"].get(k) is None else r["scores"][k] for r in rows], dtype=float) for k in names}
    diffs = [tuple(d) for d in an["graded_differences"]]

    def sp(k, ix):
        m = np.isfinite(S[k][ix])
        return al.spearman(S[k][ix][m], y[ix][m])

    def spd(a, b, ix):
        m = np.isfinite(S[a][ix]) & np.isfinite(S[b][ix])
        return al.spearman(S[a][ix][m], y[ix][m]) - al.spearman(S[b][ix][m], y[ix][m])

    def stat(ix):
        return [sp(k, ix) for k in names] + [spd(a, b, ix) for a, b in diffs]
    full = stat(np.arange(n))
    b = al.boot(stat, np.zeros(n, dtype=int), acfg, f"090:{name}:graded:{vkey(v)}")
    res["spearman"] = {SHORT[k]: {"rho": full[i], "ci": al.pair(b[i]), "n": int(np.isfinite(S[k]).sum())}
                       for i, k in enumerate(names)}
    res["difference"] = {f"{SHORT[a]}-{SHORT[c]}": {"value": full[len(names) + j], "ci": al.pair(b[len(names) + j]),
                                                    "sd": b[len(names) + j]["sd"], "usable_replicates": b[len(names) + j]["usable"]}
                         for j, (a, c) in enumerate(diffs)}
    res["distinct_rho50_values"] = int(len(set(np.round(np.log(y), 12).tolist())))
    d = res["difference"][f"{SHORT[bar['score']]}-{SHORT[bar['baseline']]}"]
    c1 = math.isfinite(d["value"]) and d["value"] >= bar["min_difference"]
    c2 = d["ci"][0] is not None and d["ci"][0] > bar["lower_bound_above"]
    res["verdict"] = {"verdict": "uninformative" if unin else ("met" if (c1 and c2) else "not met"),
                      "uninformative_because": unin, "difference_S4_minus_S0": d["value"],
                      "needs_at_least": bar["min_difference"], "interval": d["ci"],
                      "lower_bound_needs_above": bar["lower_bound_above"], "holds_numerically": bool(c1 and c2),
                      "upper_bound_below_zero": bool(d["ci"][1] is not None and d["ci"][1] < 0.0)}
    return res


def same_orbit_groups(name, orbs, rcfg):
    """Beside the registered analysis, when the set lists an orbit more than once (canonical
    index, set.json field orbit_id_index): (1) how well the measured rho_50 of the records of one
    orbit agree (the neighbours of the two records are independent draws around the same orbit,
    so this is a repeatability check of the measurement); (2) the bar with one record per orbit,
    taking the first and, separately, the last record of each orbit in the order of the set.
    Neither enters a verdict."""
    use = [o for o in orbs if o["usable"]]
    groups = collections.defaultdict(list)
    for o in use:
        groups[o.get("orbit_id_index") or o["id"]].append(o)
    multi = {k: g for k, g in groups.items() if len(g) > 1}
    if not multi:
        return None
    rows, logr = [], []
    for k, g in multi.items():
        a = [o["o3"]["primary@final"] for o in g]
        r = {"orbit_id": k, "records": [o["id"] for o in g], "rho50": [x["rho50_value"] for x in a],
             "code": [x["rho50_code"] for x in a], "S4": [o["scores"].get("S4_combined") for o in g],
             "S0": [o["scores"].get("S0_margin") for o in g]}
        if all(c == 0 for c in r["code"]):
            r["abs_log10_ratio"] = abs(math.log10(max(r["rho50"]) / min(r["rho50"])))
            logr.append(r["abs_log10_ratio"])
        rows.append(r)
    first = [g[0] for g in groups.values()]
    last = [g[-1] for g in groups.values()]
    return {"records": len(use), "distinct_orbits": len(groups), "orbits_listed_more_than_once": len(multi),
            "groups": rows, "groups_with_the_same_code": int(sum(len(set(r["code"])) == 1 for r in rows)),
            "groups_all_inside_ladder": len(logr),
            "abs_log10_ratio_of_rho50_median": float(np.median(logr)) if logr else None,
            "abs_log10_ratio_of_rho50_max": float(max(logr)) if logr else None,
            "one_record_per_orbit_first": graded(f"{name}:first_record_per_orbit", first, ("primary", "final"), rcfg),
            "one_record_per_orbit_last": graded(f"{name}:last_record_per_orbit", last, ("primary", "final"), rcfg)}


def rung_table(orbs, v, cfg):
    """Counts of neighbour labels per rung, summed over the usable orbits, and the median share."""
    use = [o for o in orbs if o["usable"]]
    out = []
    for j, rho in enumerate(cfg["o3"]["rho_ladder"]):
        cnt = collections.Counter()
        for o in use:
            for k, c in o["o3"][vkey(v)]["counts"][j].items():
                cnt[k] += c
        sh = [o["o3"][vkey(v)]["share"][j] for o in use]
        out.append({"rho": rho, "counts": dict(cnt), "share_median": float(np.median(sh)) if sh else None,
                    "share_min": float(min(sh)) if sh else None, "share_max": float(max(sh)) if sh else None,
                    "orbits_with_share_at_least_half": int(sum(s >= 0.5 for s in sh))})
    return out


def overall_rule(sets, rcfg):
    """The rule of the specification, read under the primary label at the final horizon on
    complete sets only. A set that was not run leaves the rule undetermined unless the part of
    the rule that is known already decides it."""
    rr = rcfg["analysis"]["replicated_rule"]
    verd, upper_below = {}, []
    for name in rl.SETS:
        s = sets.get(name) or {}
        g = (s.get("graded") or {}).get("primary@final") if s.get("state") == "complete" else None
        verd[name] = g["verdict"]["verdict"] if g else None
        if g and g["verdict"].get("upper_bound_below_zero"):
            upper_below.append(name)
    req, alts = rr["required_set"], rr["one_of"]
    alt_met = [a for a in alts if verd[a] == "met"]
    alt_missing = [a for a in alts if verd[a] is None]
    reasons = []
    if upper_below:
        result = "not replicated"
        reasons.append(f"a set shows a difference whose 95 % upper bound is below 0: {upper_below}")
    elif verd[req] is not None and verd[req] != "met":
        result = "not replicated"
        reasons.append(f"the bar is '{verd[req]}' on {req}")
    elif not alt_met and not alt_missing:
        result = "not replicated"
        reasons.append(f"the bar is met on neither of {alts} ({', '.join(f'{a}: {verd[a]}' for a in alts)})")
    elif verd[req] == "met" and alt_met and not alt_missing:
        result = "replicated"
        reasons.append(f"bar met on {req} and on {alt_met}; no set with an upper bound below 0")
    elif verd[req] == "met" and alt_met:
        result = "undetermined"
        reasons.append(f"bar met on {req} and on {alt_met}, but {alt_missing} has no complete output, so the condition "
                       "'no set shows a difference whose 95 % upper bound is below 0' cannot be checked for it")
    else:
        result = "undetermined"
        miss = [n for n in rl.SETS if verd[n] is None]
        reasons.append(f"no complete output for {miss}")
        if alt_met:
            reasons.append(f"the part 'met on at least one of {alts}' holds ({alt_met})")
        elif not alt_missing:
            reasons.append(f"the part 'met on at least one of {alts}' does not hold")
    return {"rule": rr["text"], "result": result, "reasons": reasons, "verdict_by_set": verd,
            "sets_with_upper_bound_below_zero": upper_below}


# ---------------------------------------------------------------------------------------------
# figure
# ---------------------------------------------------------------------------------------------
def figure(name, orbs, g, cfg, path, provisional):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    use = [o for o in orbs if o["usable"]]
    ink, ink2, grid = "#191919", "#666666", "#e6e6e6"
    # identity of a point = how its rho_50 was obtained; colour AND marker shape carry it
    kinds = ((0, "measured inside the ladder", "#257de0", "o"), (1, "censored above (placed at 3 x largest rho)", "#f47230", "^"),
             (-1, "censored below (placed at smallest rho / 3)", "#00b894", "v"))
    fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.8), sharey=True, facecolor="white")
    y = np.array([o["o3"]["primary@final"]["rho50_value"] for o in use])
    code = np.array([o["o3"]["primary@final"]["rho50_code"] for o in use])
    for ax, (key, lab) in zip(axes, (("S4_combined", "S4 = min(S2, S3), scale-free action"), ("S0_margin", "S0, linear-stability margin"))):
        x = np.array([np.nan if o["scores"].get(key) is None else o["scores"][key] for o in use], dtype=float)
        for c, text, col, mk in kinds:
            m = (code == c) & np.isfinite(x) & (x > 0)
            if m.any():
                ax.scatter(x[m], y[m], s=46, marker=mk, color=col, edgecolors="white", linewidths=1.0,
                           label=f"{text} ({int(m.sum())})", zorder=3)
        ax.set_xscale("log")
        ax.set_yscale("log")
        ladder = cfg["o3"]["rho_ladder"]
        for r in (ladder[0], ladder[-1]):
            ax.axhline(r, color=ink2, lw=0.8, ls=(0, (4, 3)), zorder=1)
        sp = (g.get("spearman") or {}).get(SHORT[key])
        ttl = f"{SHORT[key]}: Spearman with rho_50 = {al.fmt(sp['rho'])} {al.ci(sp['ci'])}" if sp else SHORT[key]
        ax.set_title(ttl, fontsize=10.5, color=ink, loc="left")
        ax.set_xlabel(lab, color=ink, fontsize=10)
        ax.grid(True, which="major", color=grid, lw=0.8, zorder=0)
        ax.tick_params(colors=ink2, labelsize=9)
        for sp_ in ax.spines.values():
            sp_.set_color(grid)
    axes[0].set_ylabel("rho_50 (distance at which the regular share falls to 1/2)", color=ink, fontsize=10)
    from matplotlib.lines import Line2D
    h, lb = axes[0].get_legend_handles_labels()
    h.append(Line2D([0], [0], color=ink2, lw=0.8, ls=(0, (4, 3))))
    lb.append("ends of the ladder")
    fig.legend(h, lb, loc="lower center", ncol=4, frameon=False, fontsize=9, labelcolor=ink)
    n = len(use)
    hz = sorted({o["n_periods"] for o in use})
    htxt = f"{hz[0]:,} periods" if len(hz) == 1 else f"{hz[0]:,} to {hz[-1]:,} periods (fixed scale-free time)"
    fig.suptitle(f"Set {name}{' (PROVISIONAL: incomplete set)' if provisional else ''}: {n} orbits\n"
                 f"primary label, regular for {htxt}; {cfg['o3']['n_neighbours']} neighbours per rung",
                 fontsize=11, color=ink, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.07, 1, 0.92))
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------------------------------------
# tables
# ---------------------------------------------------------------------------------------------
def write_csv(orbs, path):
    cols = ["id", "usable", "n_periods", "mid", "T_star_scale_free", "verdict_record", "margin_record", "S0_source",
            "closure_used", "refine_accepted", "steps_per_period", "samples_per_period", "cpu_seconds"]
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cols + list(SHORT.values()) + [f"{q}_{vkey(v)}" for v in VARIANTS for q in ("rho50", "code")]
                   + [f"share_r{j}_primary@final" for j in range(9)] + ["share_at_y_rho_primary@final"])
        for o in orbs:
            row = [o.get(c) for c in cols] + [o["scores"].get(k) for k in SHORT]
            if o["usable"]:
                for v in VARIANTS:
                    row += [o["o3"][vkey(v)]["rho50_value"], o["o3"][vkey(v)]["rho50_code"]]
                row += o["o3"]["primary@final"]["share"] + [o["o3"]["primary@final"]["y_share"]]
            w.writerow(row)


def set_tables(name, s, cfg):
    L = [f"## Set {name}\n"]
    st = s["state"]
    sset = s.get("set")
    if st == "not prepared":
        return L + ["Not prepared (no `set.json`). Nothing to report.\n"]
    L.append(f"{sset['text']}.\n")
    L.append(f"State of the outputs: **{st}**: {s['n_selected']} of {s['n_want']} orbits in the list; "
             f"{s['n_usable']} with all {rl.expected_neighbours(cfg)} neighbour results.\n")
    sel = [["eligible orbits", sset["n_eligible"]], ["orbits wanted / selected", f"{sset['n_want']} / {sset['n_selected']}"]]
    if sset.get("walked_until_index") is not None:
        sel += [["orbits walked until the last one selected", sset["walked_until_index"] + 1],
                ["twist status of the walked orbits", json.dumps(sset["counts_in_walk_up_to_last_selected"])]]
    if sset.get("eligibility_counts"):
        sel.append(["eligibility counts (stored file)", json.dumps(sset["eligibility_counts"])])
    if sset.get("T_star_range"):
        sel += [["T* of the set (catalogue), smallest to largest", f"{sset['T_star_range'][0]:.4f} to {sset['T_star_range'][1]:.4f}"],
                ["T* of the first orbit left out", al.fmt(sset["T_star_of_first_orbit_left_out"], 4)],
                ["horizon N in periods, smallest to largest", f"{sset['horizon_periods_min_max'][0]} to {sset['horizon_periods_min_max'][1]}"],
                ["catalogue states with closure above the bound / refined and used",
                 f"{sset['refine']['above_bound']} / {sset['refine']['refined_and_used']}"],
                ["closure of the catalogue states (largest) / of the states used (largest)",
                 f"{sci(sset['refine']['closure_catalogue_max'])} / {sci(sset['refine']['closure_used_max'])}"]]
    else:
        sel += [["horizon N / mid horizon (periods)", f"{sset['horizon']['n_periods']} / {sset['horizon']['mid']}"],
                ["refined states used", sset.get("refined_selected")], ["largest closure of the states used", sci(sset.get("closure_used_max"))]]
    sel += [["verdict of record of the selected orbits", json.dumps(sset.get("verdicts_selected") or dict(
        collections.Counter(str(x["verdict_record"]) for x in sset["selected"])))],
            ["source of S0", json.dumps(sset.get("S0_sources"))], ["checks", json.dumps(sset.get("checks"))]]
    L.append(al.md_table(["selection", "value"], sel))
    if st not in ("complete", "partial") or "graded" not in s:
        L.append("Neighbours not run, or not analysed (an incomplete set is analysed only with `--allow-partial`).\n")
        return L
    if s.get("provisional"):
        L.append(f"**PROVISIONAL.** Only {s['n_usable']} of {s['n_want']} orbits have their neighbours. The numbers below "
                 "are for those orbits; the verdict is not the verdict of the set and does not enter the overall rule.\n")
    gp = s["graded"]["primary@final"]
    vd = gp["verdict"]
    L.append(f"**Verdict of the bar{' (provisional)' if s.get('provisional') else ''}: {vd['verdict']}.** "
             + (f"S4 - S0 = {al.fmt(vd['difference_S4_minus_S0'])} {al.ci(vd['interval'])} (needs at least "
                f"{vd['needs_at_least']} with the lower end above {vd['lower_bound_needs_above']}); " if "interval" in vd else "")
             + f"n = {gp['n']}, censored share {al.fmt(gp['censored_share'])}"
             + (f"; uninformative because: {'; '.join(vd['uninformative_because'])}" if vd["uninformative_because"] else "")
             + ".\n")
    L.append("rho_50 against the ladder:\n")
    L.append(al.md_table(["label and horizon", "n", "inside the ladder", "below", "above", "censored share", "distinct values"],
                         [[g["text"], g["n"], g["rho50_inside_ladder"], g["rho50_below_ladder"], g["rho50_above_ladder"],
                           al.fmt(g["censored_share"]), g.get("distinct_rho50_values", "-")] for g in s["graded"].values()]))
    L.append("Spearman rank correlation with rho_50 [95 % bootstrap interval over orbits]:\n")
    gs = list(s["graded"].values())
    L.append(al.md_table(["score"] + [g["text"] for g in gs],
                         [[k] + [f"{al.fmt(g['spearman'][k]['rho'])} {al.ci(g['spearman'][k]['ci'])}" if "spearman" in g else "-"
                                 for g in gs] for k in SHORT.values()]))
    L.append("Differences of rank correlations [95 % bootstrap interval]:\n")
    dk = list(gp.get("difference", {}))
    L.append(al.md_table(["difference"] + [g["text"] for g in gs],
                         [[k] + [f"{al.fmt(g['difference'][k]['value'])} {al.ci(g['difference'][k]['ci'])}" if "difference" in g else "-"
                                 for g in gs] for k in dk]))
    L.append("Neighbour labels per rung, primary label, final horizon, summed over the orbits "
             "(regular / departed / chaotic / escape / close approach / step limit / unreliable / failed), and the regular share:\n")
    L.append(al.md_table(["rho", "labels", "share: median", "min", "max", "orbits with share >= 1/2"],
                         [[f"{r['rho']:g}", " / ".join(str(r["counts"].get(k, 0)) for k in pl.LABELS), al.fmt(r["share_median"]),
                           al.fmt(r["share_min"]), al.fmt(r["share_max"]), r["orbits_with_share_at_least_half"]]
                          for r in s["rungs"]["primary@final"]]))
    so = s.get("same_orbit")
    if so:
        L.append(f"**Records that are one orbit (not part of the registered analysis).** By the canonical index of "
                 f"experiment 012 the {so['records']} records are {so['distinct_orbits']} distinct orbits; "
                 f"{so['orbits_listed_more_than_once']} orbits are listed more than once (other starting states of the same "
                 "orbit). The bar counts records, as the specification does. Beside it, with one record per orbit:\n")
        rws = []
        for key, text in (("one_record_per_orbit_first", "first record of each orbit"), ("one_record_per_orbit_last", "last record of each orbit")):
            g = so[key]
            v = g["verdict"]
            rws.append([text, g["n"], al.fmt(g["censored_share"]),
                        *[(f"{al.fmt(g['spearman'][k]['rho'])} {al.ci(g['spearman'][k]['ci'])}" if "spearman" in g else "-") for k in ("S0", "S2", "S3", "S4")],
                        (f"{al.fmt(g['difference']['S4-S0']['value'])} {al.ci(g['difference']['S4-S0']['ci'])}" if "difference" in g else "-"),
                        v["verdict"] + (f" ({'; '.join(v['uninformative_because'])})" if v["uninformative_because"] else "")])
        L.append(al.md_table(["choice", "n", "censored share", "S0", "S2", "S3", "S4", "S4 - S0", "the bar would read"], rws))
        L.append(f"Repeatability of rho_50 between the records of one orbit (independent neighbour draws): the same censoring "
                 f"code in {so['groups_with_the_same_code']} of {so['orbits_listed_more_than_once']} groups; among the "
                 f"{so['groups_all_inside_ladder']} groups measured inside the ladder the difference of log10 rho_50 has median "
                 f"{al.fmt(so['abs_log10_ratio_of_rho50_median'])} and largest {al.fmt(so['abs_log10_ratio_of_rho50_max'])} "
                 "(a half-decade rung is 0.5).\n")
        L.append(al.md_table(["orbit", "records", "rho_50", "codes", "S0", "S4"],
                             [[r["orbit_id"], ", ".join(x.rsplit("-", 1)[-1] if "stab971" in x else x for x in r["records"]),
                               " / ".join(g3(x) for x in r["rho50"]), " / ".join(str(x) for x in r["code"]),
                               " / ".join(g3(x) for x in r["S0"]), " / ".join(g3(x) for x in r["S4"])] for r in so["groups"]]))
    h = s["health"]
    L.append(f"Run health: neighbour results {h['n_results']}; status counts {json.dumps(h['status_counts'])}; largest "
             f"relative energy error {sci(h['max_energy_err'])}; neighbours labelled unreliable (primary, final) "
             f"{h['unreliable_primary']}; CPU of the neighbour runs {h['cpu_hours']:.2f} h.\n")
    L.append("Orbits (primary label, final horizon; code 0 = inside the ladder, +1 = above, -1 = below):\n")
    rows = []
    for o in s["orbits"]:
        if not o["usable"]:
            rows.append([o["id"], o["n_periods"]] + [g3(o["scores"].get(k)) for k in ("S0_margin", "S2_twist_reach", "S3_nf_radius", "S4_combined")] + ["not run", "-", "-", "-"])
            continue
        a, b = o["o3"]["primary@final"], o["o3"]["departure_off@final"]
        rows.append([o["id"], o["n_periods"]] + [g3(o["scores"].get(k)) for k in ("S0_margin", "S2_twist_reach", "S3_nf_radius", "S4_combined")]
                    + [g3(a["rho50_value"]), a["rho50_code"], g3(b["rho50_value"]), b["rho50_code"]])
    L.append(al.md_table(["orbit", "N", "S0", "S2", "S3", "S4", "rho_50", "code", "rho_50, departure off", "code"], rows))
    return L


# ---------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--config", default=str(rl.HERE / "config_replication.json"))
    ap.add_argument("--out-root", default=None)
    ap.add_argument("--sets", default=",".join(rl.SETS))
    ap.add_argument("--allow-partial", action="store_true")
    a = ap.parse_args()
    rcfg, cfg_path, cfg_sha = rl.load_config(a.config)
    rl.be_nice(int(rcfg["nice"]))
    cfg = rl.effective_config(rcfg, rl.frozen_config(rcfg))
    root = pathlib.Path(a.out_root or (ROOT / rcfg["out_root"])).resolve()
    out = root / "analysis"
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    sets = {}
    for name in [s for s in a.sets.split(",") if s]:
        if name not in rl.SETS:
            sys.exit(f"unknown set {name}")
        d = root / name
        if name == "R1" and not (d / "set.json").exists():
            sets[name] = {"dir": str(d), "state": "not prepared"}       # the sealed folder is not looked at here
            continue
        s, orbs = load_set(d, cfg)
        if s["state"] in ("complete", "partial") and (s["state"] == "complete" or a.allow_partial):
            s["provisional"] = s["state"] != "complete"
            s["graded"] = {vkey(v): graded(name, orbs, v, rcfg) for v in VARIANTS}
            s["rungs"] = {vkey(v): rung_table(orbs, v, cfg) for v in VARIANTS[:2]}
            s["same_orbit"] = same_orbit_groups(name, orbs, rcfg)
            use = [o for o in orbs if o["usable"]]
            sc = collections.Counter()
            for o in use:
                sc.update(o["status_counts"])
            s["health"] = {"n_results": int(sum(o["n_results"] for o in use)), "status_counts": dict(sc),
                           "max_energy_err": float(max(o["max_energy_err"] for o in use)),
                           "unreliable_primary": int(sum(c["unreliable"] for o in use for c in o["o3"]["primary@final"]["counts"])),
                           "cpu_hours": float(sum(o["cpu_seconds"] for o in use)) / 3600.0}
            figure(name, orbs, s["graded"]["primary@final"], cfg, out / f"fig_{name}.png", s["provisional"])
            write_csv(orbs, out / f"orbit_table_{name}.csv")
        s["orbits"] = orbs
        sets[name] = s
    rule = overall_rule(sets, rcfg)
    summ = {"experiment": "090_replication", "specification": rcfg["specification"], "config_sha256": cfg_sha,
            "written": time.strftime("%Y-%m-%d %H:%M:%S"), "bar": rcfg["analysis"]["bar"],
            "bootstrap": {k: rcfg["analysis"][k] for k in ("bootstrap_n", "bootstrap_seed", "interval")},
            "overall": rule,
            "sets": {n: {k: v for k, v in s.items() if k != "set"} | ({"selection": {k: v for k, v in s["set"].items()
                                                                                    if k not in ("walk", "selected")}} if s.get("set") else {})
                     for n, s in sets.items()}}
    al.write_strict_json(out / "summary.json", summ)
    L = ["# Experiment 090: replication of H-graded (Amendment 1, plan). Machine-written tables\n",
         f"Written {summ['written']} by `analyse_replication.py`; config SHA-256 `{cfg_sha[:16]}`. Every number is computed "
         "here from the stage outputs named in the README. \"Regular\" means regular for N periods at distance rho by the "
         "indicators of `rfi.neighbourhood`; \"stable\" in a verdict column is the code of labeller A (linearly stable for "
         "perturbations in the plane).\n",
         "## Verdicts\n",
         al.md_table(["set", "state of the outputs", "n", "censored share", "S4 - S0 [95 % interval]", "S2 - S0", "S3 - S0", "verdict of the bar"],
                     [[n, s["state"] + (" (PROVISIONAL)" if s.get("provisional") else ""),
                       (s.get("graded") or {}).get("primary@final", {}).get("n", "-"),
                       al.fmt((s.get("graded") or {}).get("primary@final", {}).get("censored_share")),
                       *[(f"{al.fmt(s['graded']['primary@final']['difference'][k]['value'])} {al.ci(s['graded']['primary@final']['difference'][k]['ci'])}"
                          if "difference" in (s.get("graded") or {}).get("primary@final", {}) else "-") for k in ("S4-S0", "S2-S0", "S3-S0")],
                       ((s["graded"]["primary@final"]["verdict"]["verdict"] + (" (provisional, not counted)" if s.get("provisional") else ""))
                        if s.get("graded") else "-")] for n, s in sets.items()]),
         f"Overall rule: \"{rule['rule']}\".\n", f"**Result: {rule['result']}.** {' '.join(rule['reasons'])}.\n"]
    for n, s in sets.items():
        L += set_tables(n, s, cfg)
    (out / "tables.md").write_text("\n".join(L))
    for n, s in sets.items():
        g = (s.get("graded") or {}).get("primary@final")
        if g:
            v = g["verdict"]
            print(f"{n}: {s['state']}{' (PROVISIONAL)' if s.get('provisional') else ''}; n = {g['n']}; censored share "
                  f"{al.fmt(g['censored_share'])}; S4 - S0 = {al.fmt(v.get('difference_S4_minus_S0'))} {al.ci(v.get('interval'))}; "
                  f"bar: {v['verdict']}" + (f" ({'; '.join(v['uninformative_because'])})" if v["uninformative_because"] else ""))
        else:
            print(f"{n}: {s['state']}; not analysed")
    print(f"OVERALL: {rule['result']}: {' '.join(rule['reasons'])}")
    print(f"written: {out} ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
