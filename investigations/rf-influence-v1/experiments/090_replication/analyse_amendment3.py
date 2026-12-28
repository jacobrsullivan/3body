"""Experiment 090, Amendment 3 (notes/08_amendment_3_replication_extension.md): analysis of the
sets R2b and R4, with the same table for the earlier sets R2 and R3 from their stored outputs.
Reads stage outputs only; integrates nothing; writes nothing outside OUT_ROOT/<out-dir>.

    nice -n 5 .env/bin/python experiments/090_replication/analyse_amendment3.py
    ... --allow-partial --out-dir NAME   also analyse a set whose run has not ended (marked
                                         PROVISIONAL; it never enters the overall rule)

For each set, under the primary label and with the departure bound off (final horizon; the
primary label at the mid horizon is given beside them):
  * rho_50 with censoring codes (lockbox_lib.label_thresholds / summarise_orbit / rho50_coded);
  * Spearman rank correlation of each of S0..S5 with rho_50 (censored values placed at smallest
    rho / 3 and largest rho x 3, as ties), with 95 % percentile bootstrap intervals over the
    orbits of the set (2,000 replicates, seed 20261224; analyse_lockbox.boot, one resampling
    group; the random stream of a set and label is the one analyse_replication.py uses, so the
    numbers of R2 and R3 printed here equal the stored ones);
  * the differences S2 - S0 and S4 - S0 (and S3 - S0 beside them) with intervals;
  * the censored share;
  * for each of S2 and S4 the two conditions of the specification:
      (a) Spearman(score, rho_50) - Spearman(S0, rho_50) >= 0.10 with its 95 % lower bound above 0;
      (b) the 95 % lower bound of Spearman(score, rho_50) itself above 0;
    and the verdict of the set for that score: "uninformative" with fewer than 30 orbits or more
    than one third censored (this takes precedence, as in experiment 080); otherwise "met" when
    (a) and (b) hold; otherwise "not met". Verdicts are read under the primary label at the
    final horizon; the departure-off label is reported beside them and enters no verdict;
  * the overall verdict for S2 and for S4 by the rule of the specification: "replicated" when
    the verdict is "met" on both R2b and R4, "replicated on one further family set" when on one
    of the two, otherwise "not replicated". R2 and R3 are printed for reference only.

A set of which the run was stopped by its CPU budget (R2b/budget.json, stopped_by_budget) is
analysed on the orbits that were measured, and every table says so.

Writes OUT_ROOT/analysis_amendment3/: summary.json (every number), tables.md,
orbit_table_<SET>.csv, fig_<SET>.png (S2, S4 and S0 against rho_50, log axes, primary label),
check_against_stored_R2_R3.json.
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import pathlib
import sys
import time

sys.dont_write_bytecode = True      # no bytecode cache beside this folder's or the frozen files
import replication_lib as rl  # noqa: E402
from replication_lib import ROOT, pl

import numpy as np  # noqa: E402

import analyse_lockbox as al  # noqa: E402  (frozen; boot, spearman, fmt, md_table, strict JSON)
import analyse_replication as ar  # noqa: E402  (load_set, rung_table, write_csv; nothing of it is changed)

SHORT = al.SCORE_SHORT
VARIANTS = ar.VARIANTS
vkey = ar.vkey


# ---------------------------------------------------------------------------------------------
# the graded analysis of one list of orbits under one label and horizon
# ---------------------------------------------------------------------------------------------
def graded3(tag_name, orbs, v, an, scores_of=None):
    """Rank correlations, differences, conditions (a) and (b) and the verdict per registered
    score. tag_name names the random stream of the bootstrap. scores_of(orbit) -> dict replaces
    the orbit's own scores (descriptive variants only)."""
    a3 = an["amendment3"]
    acfg = {"bootstrap_seed": an["bootstrap_seed"], "bootstrap_n": an["bootstrap_n"], "interval": an["interval"]}
    rows = [{"id": o["id"], "scores": (scores_of(o) if scores_of else o["scores"]), "rho50": o["o3"][vkey(v)]["rho50_value"],
             "code": o["o3"][vkey(v)]["rho50_code"]} for o in orbs if o["usable"]]
    n = len(rows)
    codes = collections.Counter(r["code"] for r in rows)
    cens = (n - codes.get(0, 0)) / n if n else None
    res = {"stream": f"090:{tag_name}:graded:{vkey(v)}", "variant": vkey(v), "text": ar.VTEXT[v], "n": n,
           "rho50_inside_ladder": codes.get(0, 0), "rho50_below_ladder": codes.get(-1, 0),
           "rho50_above_ladder": codes.get(1, 0), "censored_share": cens}
    un = a3["uninformative"]
    unin = []
    if n < un["min_orbits"]:
        unin.append(f"fewer than {un['min_orbits']} orbits ({n})")
    if cens is not None and cens > un["max_censored_share"]:
        unin.append(f"more than one third with a censored rho_50 ({n - codes.get(0, 0)} of {n})")
    res["uninformative_because"] = unin
    if n < 4:
        res["verdicts"] = {SHORT[k]: {"verdict": "uninformative", "uninformative_because": unin or ["fewer than 4 orbits"]}
                           for k in a3["registered_scores"]}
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
    b = al.boot(stat, np.zeros(n, dtype=int), acfg, f"090:{tag_name}:graded:{vkey(v)}")
    res["spearman"] = {SHORT[k]: {"rho": full[i], "ci": al.pair(b[i]), "n": int(np.isfinite(S[k]).sum())}
                       for i, k in enumerate(names)}
    res["difference"] = {f"{SHORT[a]}-{SHORT[c]}": {"value": full[len(names) + j], "ci": al.pair(b[len(names) + j]),
                                                    "sd": b[len(names) + j]["sd"], "usable_replicates": b[len(names) + j]["usable"]}
                         for j, (a, c) in enumerate(diffs)}
    res["distinct_rho50_values"] = int(len(set(np.round(np.log(y), 12).tolist())))
    ca, cb = a3["condition_a"], a3["condition_b"]
    base = SHORT[a3["baseline"]]
    res["verdicts"] = {}
    for k in a3["registered_scores"]:
        s = SHORT[k]
        d, own = res["difference"][f"{s}-{base}"], res["spearman"][s]
        a_ok = bool(math.isfinite(d["value"]) and d["value"] >= ca["min_difference"]
                    and d["ci"][0] is not None and d["ci"][0] > ca["lower_bound_above"])
        b_ok = bool(own["ci"][0] is not None and own["ci"][0] > cb["lower_bound_above"])
        res["verdicts"][s] = {
            "verdict": "uninformative" if unin else ("met" if (a_ok and b_ok) else "not met"),
            "uninformative_because": unin,
            "a_difference": d["value"], "a_interval": d["ci"], "a_holds_numerically": a_ok,
            "b_spearman": own["rho"], "b_interval": own["ci"], "b_holds_numerically": b_ok,
            "a_and_b_hold_numerically": bool(a_ok and b_ok),
            "difference_upper_bound_below_zero": bool(d["ci"][1] is not None and d["ci"][1] < 0.0)}
    return res


def overall_rule(sets, an):
    """The rule of the specification for each registered score, read under the primary label at
    the final horizon. A set counts when its verdict for the score is "met"; "uninformative" and
    "not met" both count as "(a) and (b) do not hold on that set", and the text says which."""
    a3 = an["amendment3"]
    out = {}
    for k in a3["registered_scores"]:
        s = SHORT[k]
        verd, notes = {}, []
        for name in a3["rule_sets"]:
            st = sets.get(name) or {}
            g = (st.get("graded") or {}).get("primary@final") if st.get("counts_in_rule") else None
            verd[name] = g["verdicts"][s]["verdict"] if g else None
            if g and st.get("budget_limited"):
                notes.append(f"{name} is budget-limited: {st['n_usable']} of {st['n_selected']} orbits measured")
        missing = [n for n, v in verd.items() if v is None]
        met = [n for n, v in verd.items() if v == "met"]
        unin = [n for n, v in verd.items() if v == "uninformative"]
        if missing:
            result = "undetermined"
            notes.append(f"no complete output for {missing}")
        elif len(met) == len(a3["rule_sets"]):
            result = a3["rule"]["both"]
        elif len(met) == 1:
            result = a3["rule"]["one"]
            notes.append(f"(a) and (b) hold on {met[0]}")
        else:
            result = a3["rule"]["none"]
        if unin and not missing:
            notes.append(f"uninformative by the bar's own rule on {unin}: for such a set the verdict says that the "
                         "measurement could not decide, not that the conditions were tested and failed")
        out[s] = {"result": result, "verdict_by_set": verd, "notes": notes}
    return {"rule": a3["rule"]["text"], "by_score": out,
            "under_the_rule_of_amendment_1": a3["amendment1_rule_verdict"]}


# ---------------------------------------------------------------------------------------------
# figure: S2, S4 and S0 against rho_50
# ---------------------------------------------------------------------------------------------
def figure(name, orbs, g, cfg, path, note):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    use = [o for o in orbs if o["usable"]]
    ink, ink2, grid = "#191919", "#666666", "#e6e6e6"
    # identity of a point = how its rho_50 was obtained; colour AND marker shape carry it
    kinds = ((0, "measured inside the ladder", "#257de0", "o"), (1, "censored above (placed at 3 x largest rho)", "#f47230", "^"),
             (-1, "censored below (placed at smallest rho / 3)", "#00b894", "v"))
    panels = (("S2_twist_reach", "S2, twist reach (scale-free action)"), ("S4_combined", "S4 = min(S2, S3) (scale-free action)"),
              ("S0_margin", "S0, linear-stability margin"))
    fig, axes = plt.subplots(1, 3, figsize=(15.0, 5.0), sharey=True, facecolor="white")
    y = np.array([o["o3"]["primary@final"]["rho50_value"] for o in use])
    code = np.array([o["o3"]["primary@final"]["rho50_code"] for o in use])
    for ax, (key, lab) in zip(axes, panels):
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
    h, lb = axes[0].get_legend_handles_labels()
    h.append(Line2D([0], [0], color=ink2, lw=0.8, ls=(0, (4, 3))))
    lb.append("ends of the ladder")
    fig.legend(h, lb, loc="lower center", ncol=4, frameon=False, fontsize=9, labelcolor=ink)
    n = len(use)
    hz = sorted({o["n_periods"] for o in use})
    htxt = f"{hz[0]:,} periods" if len(hz) == 1 else f"{hz[0]:,} to {hz[-1]:,} periods (fixed scale-free time, floor {hz[0]:,})"
    fig.suptitle(f"Set {name}{note}: {n} orbits\n"
                 f"primary label, regular for {htxt}; {cfg['o3']['n_neighbours']} neighbours per rung; "
                 "intervals: 95 % bootstrap over orbits",
                 fontsize=11, color=ink, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.07, 1, 0.91))
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------------------------------------
# descriptive: the scale-free period as a third variable (not in the specification; no verdict)
# ---------------------------------------------------------------------------------------------
def _ranks(x):
    from scipy import stats
    return stats.rankdata(x)


def _partial(x, y, z):
    """Partial Spearman correlation of x and y given z (Pearson partial correlation of ranks)."""
    rx, ry, rz = _ranks(x), _ranks(y), _ranks(z)
    if np.ptp(rx) == 0 or np.ptp(ry) == 0 or np.ptp(rz) == 0:
        return float("nan")
    c = np.corrcoef(np.vstack([rx, ry, rz]))
    den = math.sqrt(max((1 - c[0, 2] ** 2) * (1 - c[1, 2] ** 2), 0.0))
    return float((c[0, 1] - c[0, 2] * c[1, 2]) / den) if den > 0 else float("nan")


def period_check(name, orbs, an):
    """How rho_50 and the scores relate to the scale-free period T* of the orbit, and the rank
    correlation of S2 and S4 with rho_50 at fixed rank of T* (partial Spearman). Descriptive: the
    specification names no such baseline. For R2b it matters because 99 of 101 orbits are run for
    the floor of 300 periods, so the scale-free length of a run grows in proportion to T*."""
    acfg = {"bootstrap_seed": an["bootstrap_seed"], "bootstrap_n": an["bootstrap_n"], "interval": an["interval"]}
    use = [o for o in orbs if o["usable"]]
    out = {}
    for lab in ("primary@final", "departure_off@final"):
        y = np.array([o["o3"][lab]["rho50_value"] for o in use], dtype=float)
        t = np.array([o["T_star_scale_free"] for o in use], dtype=float)
        S = {k: np.array([o["scores"][k] for o in use], dtype=float) for k in ("S0_margin", "S2_twist_reach", "S4_combined")}

        def stat(ix):
            return [al.spearman(t[ix], y[ix]), al.spearman(S["S2_twist_reach"][ix], t[ix]), al.spearman(S["S4_combined"][ix], t[ix]),
                    al.spearman(S["S0_margin"][ix], t[ix]), _partial(S["S2_twist_reach"][ix], y[ix], t[ix]),
                    _partial(S["S4_combined"][ix], y[ix], t[ix]), _partial(S["S0_margin"][ix], y[ix], t[ix])]
        full = stat(np.arange(len(use)))
        b = al.boot(stat, np.zeros(len(use), dtype=int), acfg, f"090:{name}:period_check:{lab}")
        keys = ("Spearman(T*, rho_50)", "Spearman(S2, T*)", "Spearman(S4, T*)", "Spearman(S0, T*)",
                "partial Spearman(S2, rho_50) given T*", "partial Spearman(S4, rho_50) given T*", "partial Spearman(S0, rho_50) given T*")
        out[lab] = {k: {"rho": full[i], "ci": al.pair(b[i])} for i, k in enumerate(keys)}
        out[lab]["T_star_min_max"] = [float(t.min()), float(t.max())]
        out[lab]["scale_free_run_length_min_max"] = [float(min(o["n_periods"] * o["T_star_scale_free"] for o in use)),
                                                     float(max(o["n_periods"] * o["T_star_scale_free"] for o in use))]
    return out


# ---------------------------------------------------------------------------------------------
# descriptive extras of R2b (none enters a verdict)
# ---------------------------------------------------------------------------------------------
def r2b_extras(orbs, sset, an, root, cfg_ref):
    use = [o for o in orbs if o["usable"]]
    out = {}
    v = ("primary", "final")
    # (1) orbits that R2 had measured (their results were known when the amendment was written)
    #     against orbits with no earlier measurement
    fresh = [o for o in use if not o.get("orbit_measured_in_R2")]
    seen = [o for o in use if o.get("orbit_measured_in_R2")]
    out["orbits_not_measured_in_R2"] = {vkey(w): graded3("R2b:not_in_R2", fresh, w, an) for w in VARIANTS[:2]}
    out["orbits_measured_in_R2"] = {vkey(w): graded3("R2b:in_R2", seen, w, an) for w in VARIANTS[:2]}
    # (2) S3 and S4 depend on the starting state: the same rho_50 against the scores of the OTHER
    #     eligible record of the orbit (where one exists; else the orbit's own scores)
    groups = {g["records"][0]: g for g in sset["checks"]["records_of_one_orbit"]["groups"]}
    names = list(an["graded_scores"])

    def other(o):
        g = groups.get(o["id"])
        return dict(o["scores"]) if g is None else {k: g[k][-1] for k in names}
    out["scores_of_the_other_record"] = {
        "orbits_with_another_eligible_record": int(sum(o["id"] in groups for o in use)),
        vkey(v): graded3("R2b:other_record_scores", use, v, an, scores_of=other)}
    # (3) the 25 records that R2 measured at N = max(100, ...) and R2b at N = max(300, ...): same
    #     reference state and the same neighbour draws, so this is the effect of the longer run
    r2s, r2o = ar.load_set(root / "R2", cfg_ref)
    by = {o["id"]: o for o in r2o if o.get("usable")}
    rows = []
    for o in use:
        p = by.get(o["id"])
        if p is None:
            continue
        for lab in ("primary@final", "departure_off@final"):
            a, b = p["o3"][lab], o["o3"][lab]
            rows.append({"id": o["id"], "label": lab, "N_R2": p["n_periods"], "N_R2b": o["n_periods"],
                         "rho50_R2": a["rho50_value"], "code_R2": a["rho50_code"],
                         "rho50_R2b": b["rho50_value"], "code_R2b": b["rho50_code"],
                         "share_R2": a["share"], "share_R2b": b["share"]})
    cmp_ = {}
    for lab in ("primary@final", "departure_off@final"):
        rr = [r for r in rows if r["label"] == lab]
        same_n = [r for r in rr if r["N_R2"] == r["N_R2b"]]
        longer = [r for r in rr if r["N_R2"] != r["N_R2b"]]
        ins = [r for r in longer if r["code_R2"] == 0 and r["code_R2b"] == 0]
        dl = [math.log10(r["rho50_R2b"] / r["rho50_R2"]) for r in ins]
        cmp_[lab] = {"common_records": len(rr), "with_the_same_horizon": len(same_n),
                     "same_horizon_and_identical_shares": int(sum(r["share_R2"] == r["share_R2b"] for r in same_n)),
                     "with_a_longer_horizon_in_R2b": len(longer),
                     "longer: same censoring code": int(sum(r["code_R2"] == r["code_R2b"] for r in longer)),
                     "longer: both inside the ladder": len(ins),
                     "longer: rho50 smaller in R2b": int(sum(d < 0 for d in dl)),
                     "longer: rho50 equal": int(sum(d == 0 for d in dl)),
                     "longer: rho50 larger in R2b": int(sum(d > 0 for d in dl)),
                     "longer: median log10(rho50 R2b / rho50 R2)": float(np.median(dl)) if dl else None,
                     "longer: largest absolute log10 ratio": float(max(abs(d) for d in dl)) if dl else None}
    out["against_R2_on_common_records"] = {"summary": cmp_, "rows": rows}
    # (4) horizon in periods
    out["horizon_counts_measured"] = {str(k): n for k, n in sorted(collections.Counter(o["n_periods"] for o in use).items())}
    return out


# ---------------------------------------------------------------------------------------------
# tables
# ---------------------------------------------------------------------------------------------
def cell(x):
    return f"{al.fmt(x['rho'])} {al.ci(x['ci'])}" if x else "-"


def dcell(x):
    return f"{al.fmt(x['value'])} {al.ci(x['ci'])}" if x else "-"


def yn(x):
    return "holds" if x else "does not hold"


def verdict_rows(sets, names, lab):
    rows = []
    for n in names:
        s = sets.get(n) or {}
        g = (s.get("graded") or {}).get(lab)
        if not g or "spearman" not in g:
            rows.append([n, s.get("state_text", s.get("state", "-"))] + ["-"] * 9)
            continue
        for sc in ("S2", "S4"):
            vd = g["verdicts"][sc]
            rows.append([n, sc, g["n"], f"{g['rho50_inside_ladder']} / {g['rho50_below_ladder']} / {g['rho50_above_ladder']}",
                         al.fmt(g["censored_share"]), cell(g["spearman"]["S0"]), cell(g["spearman"][sc]),
                         dcell(g["difference"][f"{sc}-S0"]), yn(vd["a_holds_numerically"]), yn(vd["b_holds_numerically"]),
                         vd["verdict"] + (f" ({'; '.join(vd['uninformative_because'])})" if vd["uninformative_because"] else "")
                         + (" [PROVISIONAL]" if s.get("provisional") else "")])
    return rows


VHEAD = ["set", "score", "n", "rho_50 inside / below / above", "censored share", "Spearman(S0, rho_50) [95 %]",
         "Spearman(score, rho_50) [95 %]", "score - S0 [95 %]", "(a)", "(b)", "verdict of the set"]


def set_tables(name, s, cfg):
    L = [f"## Set {name}\n"]
    sset = s.get("set")
    if s["state"] == "not prepared":
        return L + ["Not prepared (no `set.json`). Nothing to report.\n"]
    L.append(f"{sset['text']}.\n")
    L.append(f"State of the outputs: **{s['state_text']}**; {s['n_selected']} orbits in the list, {s['n_usable']} with all "
             f"{rl.expected_neighbours(cfg)} neighbour results.\n")
    if "graded" not in s:
        L.append("Neighbours not run, or the run has not ended (such a set is analysed only with `--allow-partial`).\n")
        return L
    if s.get("provisional"):
        L.append("**PROVISIONAL.** The run of this set has not ended. The numbers below are for the orbits measured so far "
                 "and enter no verdict.\n")
    if s.get("budget_limited"):
        b = s["budget"]
        L.append(f"**Budget-limited.** The run was stopped by its CPU budget ({b['cpu_hours_spent']:.2f} of "
                 f"{b['budget_cpu_hours']:g} CPU hours spent). Measured: the first {s['n_usable']} orbits in order of "
                 f"increasing T*; not measured: {len(b['orbits_not_measured'])} (`budget.json`). Every number below is for "
                 "the measured orbits.\n")
    L.append("rho_50 against the ladder:\n")
    gs = list(s["graded"].values())
    L.append(al.md_table(["label and horizon", "n", "inside the ladder", "below", "above", "censored share", "distinct values"],
                         [[g["text"], g["n"], g["rho50_inside_ladder"], g["rho50_below_ladder"], g["rho50_above_ladder"],
                           al.fmt(g["censored_share"]), g.get("distinct_rho50_values", "-")] for g in gs]))
    L.append("Spearman rank correlation with rho_50 [95 % bootstrap interval over orbits]:\n")
    L.append(al.md_table(["score"] + [g["text"] for g in gs],
                         [[k] + [cell(g["spearman"][k]) if "spearman" in g else "-" for g in gs] for k in SHORT.values()]))
    L.append("Differences of rank correlations [95 % bootstrap interval]:\n")
    dk = list(s["graded"]["primary@final"].get("difference", {}))
    L.append(al.md_table(["difference"] + [g["text"] for g in gs],
                         [[k] + [dcell(g["difference"][k]) if "difference" in g else "-" for g in gs] for k in dk]))
    L.append("Conditions and verdicts by label (the registered verdict is the one under the primary label at the final "
             "horizon; the other columns enter no verdict):\n")
    L.append(al.md_table(["score", "label and horizon", "(a) score - S0 >= 0.10, lower bound > 0", "(b) lower bound of Spearman(score) > 0",
                          "reading"],
                         [[sc, g["text"], f"{dcell(g['difference'][f'{sc}-S0'])}: {yn(g['verdicts'][sc]['a_holds_numerically'])}",
                           f"{cell(g['spearman'][sc])}: {yn(g['verdicts'][sc]['b_holds_numerically'])}",
                           g["verdicts"][sc]["verdict"]] for sc in ("S2", "S4") for g in gs if "spearman" in g]))
    L.append("Neighbour labels per rung, summed over the orbits (regular / departed / chaotic / escape / close approach / "
             "step limit / unreliable / failed), and the regular share:\n")
    for lab in ("primary@final", "departure_off@final"):
        L.append(f"{s['graded'][lab]['text']}:\n")
        L.append(al.md_table(["rho", "labels", "share: median", "min", "max", "orbits with share >= 1/2"],
                             [[f"{r['rho']:g}", " / ".join(str(r["counts"].get(k, 0)) for k in pl.LABELS), al.fmt(r["share_median"]),
                               al.fmt(r["share_min"]), al.fmt(r["share_max"]), r["orbits_with_share_at_least_half"]]
                              for r in s["rungs"][lab]]))
    h = s["health"]
    L.append(f"Run health: neighbour results {h['n_results']}; status counts {json.dumps(h['status_counts'])}; largest "
             f"relative energy error {ar.sci(h['max_energy_err'])}; neighbours labelled unreliable (primary, final) "
             f"{h['unreliable_primary']}; CPU of the neighbour runs {h['cpu_hours']:.2f} h.\n")
    pc = s.get("period_check")
    if pc:
        p0 = pc["primary@final"]
        L.append("The scale-free period T* as a third variable (descriptive; the specification names no such baseline; "
                 "T* here is the scale-free period of `rfi.neighbourhood`, T |E|^(3/2) / M^(5/2) with M the total mass, "
                 "which for three unit masses is the Sofia T* divided by 3^(5/2) = 15.59; "
                 f"T* from {ar.g3(p0['T_star_min_max'][0])} to {ar.g3(p0['T_star_min_max'][1])}; scale-free length of a run "
                 f"N x T* from {ar.g3(p0['scale_free_run_length_min_max'][0])} to {ar.g3(p0['scale_free_run_length_min_max'][1])}):\n")
        keys = [k for k in p0 if k.startswith(("Spearman", "partial"))]
        L.append(al.md_table(["quantity"] + [s["graded"][lab]["text"] for lab in pc],
                             [[k] + [cell(pc[lab][k]) for lab in pc] for k in keys]))
    ex = s.get("extras")
    if ex:
        L.append("### Beside the registered analysis of R2b (descriptive; none of this enters a verdict)\n")
        rows = []
        for key, text in (("orbits_not_measured_in_R2", "orbits with no measurement in R2"), ("orbits_measured_in_R2", "orbits that R2 had measured")):
            for lab, g in ex[key].items():
                if "spearman" not in g:
                    rows.append([text, g["text"], g["n"]] + ["-"] * 7)
                    continue
                rows.append([text, g["text"], g["n"], al.fmt(g["censored_share"]), cell(g["spearman"]["S0"]), cell(g["spearman"]["S2"]),
                             cell(g["spearman"]["S4"]), dcell(g["difference"]["S2-S0"]), dcell(g["difference"]["S4-S0"]),
                             f"S2: {g['verdicts']['S2']['verdict']}; S4: {g['verdicts']['S4']['verdict']}"])
        L.append("Subsets by whether R2 had already measured the orbit (R2's results were known when Amendment 3 was written):\n")
        L.append(al.md_table(["subset", "label", "n", "censored share", "S0", "S2", "S4", "S2 - S0", "S4 - S0", "the conditions would read"], rows))
        g = ex["scores_of_the_other_record"]["primary@final"]
        if "spearman" in g:
            L.append(f"Scores taken from the other eligible record of the same orbit ({ex['scores_of_the_other_record']['orbits_with_another_eligible_record']} "
                     "of the measured orbits have one; rho_50 unchanged, primary label). S0 and S2 are functions of the orbit; "
                     "S3 and S4 change with the starting state:\n")
            L.append(al.md_table(["score", "registered record (first by id)", "other record"],
                                 [[k, cell(s["graded"]["primary@final"]["spearman"][k]), cell(g["spearman"][k])] for k in SHORT.values()]
                                 + [[k, dcell(s["graded"]["primary@final"]["difference"][k]), dcell(g["difference"][k])] for k in dk]
                                 + [["reading for S4", s["graded"]["primary@final"]["verdicts"]["S4"]["verdict"], g["verdicts"]["S4"]["verdict"]]]))
        c = ex["against_R2_on_common_records"]["summary"]
        L.append("The records that R2 measured, against their measurement here (same reference state, same neighbour draws; "
                 "R2 ran max(100, round(9238 / T*)) periods, R2b max(300, round(9238 / T*))):\n")
        keys = list(next(iter(c.values())))
        L.append(al.md_table(["quantity"] + list(c), [[k] + [al.fmt(c[lab][k]) for lab in c] for k in keys]))
        L.append(f"Horizons of the measured orbits (periods: orbits): {json.dumps(ex['horizon_counts_measured'])}.\n")
    L.append("Orbits (final horizon; code 0 = inside the ladder, +1 = above, -1 = below):\n")
    rows = []
    for o in s["orbits"]:
        sc_ = [ar.g3(o["scores"].get(k)) for k in ("S0_margin", "S2_twist_reach", "S3_nf_radius", "S4_combined")]
        if not o["usable"]:
            rows.append([o["id"], o["n_periods"]] + sc_ + ["not measured", "-", "-", "-"])
            continue
        a, b = o["o3"]["primary@final"], o["o3"]["departure_off@final"]
        rows.append([o["id"], o["n_periods"]] + sc_ + [ar.g3(a["rho50_value"]), a["rho50_code"], ar.g3(b["rho50_value"]), b["rho50_code"]])
    L.append(al.md_table(["orbit", "N", "S0", "S2", "S3", "S4", "rho_50 (primary)", "code", "rho_50 (departure off)", "code"], rows))
    return L


# ---------------------------------------------------------------------------------------------
def analyse_set(name, root, rcfg, cfg, allow_partial, fig_dir, an):
    d = root / name
    s, orbs = ar.load_set(d, cfg)
    s["orbits"] = orbs
    if s["state"] == "not prepared":
        s["state_text"] = "not prepared"
        return s
    bf = d / "budget.json"
    budget = json.loads(bf.read_text()) if bf.exists() else None
    usable = [o["id"] for o in orbs if o["usable"]]
    s["budget"] = budget
    s["budget_limited"] = bool(budget and budget.get("stopped_by_budget") and s["state"] == "partial"
                               and usable == budget.get("orbits_measured"))
    if s["state"] == "complete":
        s["state_text"], s["counts_in_rule"], s["provisional"] = "complete", True, False
    elif s["budget_limited"]:
        s["state_text"] = (f"budget-limited: the first {len(usable)} of {s['n_selected']} orbits in order of increasing T* "
                           "(run stopped by the CPU budget)")
        s["counts_in_rule"], s["provisional"] = True, False
    elif s["state"] == "partial" and allow_partial:
        s["state_text"], s["counts_in_rule"], s["provisional"] = f"partial (run not ended): {len(usable)} orbits", False, True
    else:
        s["state_text"], s["counts_in_rule"] = s["state"], False
        return s
    s["graded"] = {vkey(v): graded3(name, orbs, v, an) for v in VARIANTS}
    s["rungs"] = {vkey(v): ar.rung_table(orbs, v, cfg) for v in VARIANTS[:2]}
    use = [o for o in orbs if o["usable"]]
    sc = collections.Counter()
    for o in use:
        sc.update(o["status_counts"])
    s["health"] = {"n_results": int(sum(o["n_results"] for o in use)), "status_counts": dict(sc),
                   "max_energy_err": float(max(o["max_energy_err"] for o in use)),
                   "unreliable_primary": int(sum(c["unreliable"] for o in use for c in o["o3"]["primary@final"]["counts"])),
                   "cpu_hours": float(sum(o["cpu_seconds"] for o in use)) / 3600.0,
                   "cpu_seconds_per_orbit_min_median_max": [float(f(np.array([o["cpu_seconds"] for o in use])))
                                                           for f in (np.min, np.median, np.max)]}
    s["period_check"] = period_check(name, orbs, an)
    note = " (PROVISIONAL: run not ended)" if s["provisional"] else (" (budget-limited)" if s["budget_limited"] else "")
    figure(name, orbs, s["graded"]["primary@final"], cfg, fig_dir / f"fig_{name}.png", note)
    ar.write_csv(orbs, fig_dir / f"orbit_table_{name}.csv")
    return s


def check_stored(sets, root):
    """The numbers of R2 and R3 recomputed here against results/090_replication/analysis/summary.json."""
    f = root / "analysis" / "summary.json"
    if not f.exists():
        return {"available": False}
    old = json.loads(f.read_text())
    worst, n_cmp, rows = 0.0, 0, []
    for name in ("R2", "R3"):
        for lab, g in ((sets.get(name) or {}).get("graded") or {}).items():
            og = old["sets"][name]["graded"][lab]
            pairs = [(f"n", g["n"], og["n"]), ("censored_share", g["censored_share"], og["censored_share"])]
            for k in SHORT.values():
                pairs += [(f"{k} rho", g["spearman"][k]["rho"], og["spearman"][k]["rho"]),
                          (f"{k} lo", g["spearman"][k]["ci"][0], og["spearman"][k]["ci"][0]),
                          (f"{k} hi", g["spearman"][k]["ci"][1], og["spearman"][k]["ci"][1])]
            for k in ("S4-S0", "S2-S0", "S3-S0"):
                pairs += [(f"{k} value", g["difference"][k]["value"], og["difference"][k]["value"]),
                          (f"{k} lo", g["difference"][k]["ci"][0], og["difference"][k]["ci"][0]),
                          (f"{k} hi", g["difference"][k]["ci"][1], og["difference"][k]["ci"][1])]
            for what, a, b in pairs:
                dlt = abs(float(a) - float(b))
                n_cmp += 1
                worst = max(worst, dlt)
                if dlt > 1e-12:
                    rows.append({"set": name, "label": lab, "what": what, "here": a, "stored": b})
    return {"available": True, "stored_file": str(f.relative_to(ROOT)), "stored_file_sha256": pl.sha256(f),
            "numbers_compared": n_cmp, "largest_absolute_difference": worst, "differences_above_1e-12": rows}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--config", default=str(rl.HERE / "config_amendment3.json"))
    ap.add_argument("--out-root", default=None)
    ap.add_argument("--out-dir", default=None, help="folder name under OUT_ROOT (default: analysis.out_dir of the config)")
    ap.add_argument("--allow-partial", action="store_true")
    a = ap.parse_args()
    rcfg, cfg_path, cfg_sha = rl.load_config(a.config)
    rl.be_nice(int(rcfg["nice"]))
    cfg = rl.effective_config(rcfg, rl.frozen_config(rcfg))
    an = rcfg["analysis"]
    a3 = an["amendment3"]
    rcfg_ref, ref_path, ref_sha = rl.load_config(rl.HERE / a3["reference_config"])
    cfg_ref = rl.effective_config(rcfg_ref, rl.frozen_config(rcfg_ref))
    for k in ("bootstrap_n", "bootstrap_seed", "interval", "censor_factor", "graded_scores"):
        if rcfg_ref["analysis"][k] != an[k]:
            sys.exit(f"REFUSED: analysis.{k} differs between the two configs")
    root = pathlib.Path(a.out_root or (ROOT / rcfg["out_root"])).resolve()
    name_out = a.out_dir or an["out_dir"]
    if name_out == "analysis":
        sys.exit("REFUSED: results/090_replication/analysis/ holds the analysis of Amendment 1 and is not overwritten")
    if a.allow_partial and name_out == an["out_dir"]:
        sys.exit("REFUSED: a provisional analysis (--allow-partial) goes to another folder: give --out-dir")
    out = root / name_out
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    sets = {}
    for name in a3["rule_sets"]:
        sets[name] = analyse_set(name, root, rcfg, cfg, a.allow_partial, out, an)
    for name in a3["reference_sets"]:
        sets[name] = analyse_set(name, root, rcfg_ref, cfg_ref, False, out, an)
    s = sets.get("R2b")
    if s and "graded" in s:
        s["extras"] = r2b_extras(s["orbits"], s["set"], an, root, cfg_ref)
    rule = overall_rule(sets, an)
    chk = check_stored(sets, root)
    al.write_strict_json(out / "check_against_stored_R2_R3.json", chk)
    summ = {"experiment": "090_replication, Amendment 3", "specification": rcfg["specification"],
            "specification_sha256_now": pl.sha256(ROOT / rcfg["specification"]["file"]),
            "config_sha256": cfg_sha, "reference_config_sha256": ref_sha,
            "written": time.strftime("%Y-%m-%d %H:%M:%S"), "amendment3": a3,
            "bootstrap": {k: an[k] for k in ("bootstrap_n", "bootstrap_seed", "interval")},
            "overall": rule, "check_against_stored_R2_R3": {k: v for k, v in chk.items() if k != "differences_above_1e-12"},
            "sets": {n: {k: v for k, v in s.items() if k != "set"} | ({"selection": {k: v for k, v in s["set"].items()
                                                                                    if k not in ("walk", "selected")}} if s.get("set") else {})
                     for n, s in sets.items()}}
    al.write_strict_json(out / "summary.json", summ)

    L = ["# Experiment 090, Amendment 3: replication of H-graded, extended. Machine-written tables\n",
         f"Written {summ['written']} by `analyse_amendment3.py`; config SHA-256 `{cfg_sha[:16]}`; specification "
         f"`{rcfg['specification']['file']}`. Every number is computed here from the stage outputs named in the README. "
         "\"Regular\" means regular for N periods at distance rho by the indicators of `rfi.neighbourhood`; \"stable\" in a "
         "verdict column is the code of labeller A (linearly stable for perturbations in the plane). Intervals are 95 % "
         "percentile bootstrap intervals over the orbits of a set (2,000 replicates, seed 20261224).\n",
         "## Verdicts (primary label, final horizon)\n",
         "Conditions: (a) Spearman(score, rho_50) - Spearman(S0, rho_50) at least 0.10 with its 95 % lower bound above 0; "
         "(b) the 95 % lower bound of Spearman(score, rho_50) above 0. A set is uninformative with fewer than 30 orbits or "
         "more than one third censored.\n",
         al.md_table(VHEAD, verdict_rows(sets, a3["rule_sets"], "primary@final")),
         f"Rule: \"{rule['rule']}\"\n"]
    for sc, r in rule["by_score"].items():
        L.append(f"**{sc}: {r['result']}.** Verdict by set: {json.dumps(r['verdict_by_set'])}."
                 + (" " + "; ".join(r["notes"]) + "." if r["notes"] else "") + "\n")
    L.append(f"Under the rule of Amendment 1: {rule['under_the_rule_of_amendment_1']} (stated by the specification; not computed here).\n")
    L += ["## The same conditions with the departure bound off (beside the verdicts; enters no rule)\n",
          al.md_table(VHEAD, verdict_rows(sets, a3["rule_sets"], "departure_off@final")),
          "## The earlier sets R2 and R3, from their stored outputs (for reference; not part of the new rule)\n",
          "Primary label, final horizon:\n", al.md_table(VHEAD, verdict_rows(sets, a3["reference_sets"], "primary@final")),
          "Departure bound off:\n", al.md_table(VHEAD, verdict_rows(sets, a3["reference_sets"], "departure_off@final")),
          (f"Check: {chk['numbers_compared']} numbers of R2 and R3 recomputed here (rank correlations, differences, interval "
           f"ends, counts) against `{chk['stored_file']}`: largest absolute difference {chk['largest_absolute_difference']:.1e}.\n"
           if chk.get("available") else "Check against the stored analysis of R2 and R3: stored file not found.\n")]
    for n in list(a3["rule_sets"]) + list(a3["reference_sets"]):
        L += set_tables(n, sets[n], cfg)
    (out / "tables.md").write_text("\n".join(L))

    print("\nVERDICTS, primary label, final horizon (rule sets)")
    print(al.md_table(VHEAD, verdict_rows(sets, a3["rule_sets"], "primary@final")))
    print("The same with the departure bound off (enters no rule)")
    print(al.md_table(VHEAD, verdict_rows(sets, a3["rule_sets"], "departure_off@final")))
    print("Earlier sets R2 and R3 from their stored outputs (for reference; not part of the new rule), primary label")
    print(al.md_table(VHEAD, verdict_rows(sets, a3["reference_sets"], "primary@final")))
    print("Earlier sets, departure bound off")
    print(al.md_table(VHEAD, verdict_rows(sets, a3["reference_sets"], "departure_off@final")))
    for sc, r in rule["by_score"].items():
        print(f"OVERALL {sc}: {r['result']}; by set {r['verdict_by_set']}" + ("; " + "; ".join(r["notes"]) if r["notes"] else ""))
    print(f"Under the rule of Amendment 1: {rule['under_the_rule_of_amendment_1']}")
    if chk.get("available"):
        print(f"check against the stored analysis of R2 and R3: {chk['numbers_compared']} numbers, largest absolute difference "
              f"{chk['largest_absolute_difference']:.1e}")
    print(f"written: {out} ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
