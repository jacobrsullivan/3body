"""Round 4: the conclusion of the test (patterns, mark, combination, named rule, horizon part).

STATUS: written in the DEVELOPMENT PHASE of round 4 (27 December 2026) by an AI research agent
(task label `analysis`); run on made-up tables and on development orbits only. It becomes
binding when the round-4 freeze manifest lists its checksum. Read, in whole or in part, by three
adversarial reviews, by the check of their repair and by the comparison of the lock with the
pipeline (27 December 2026; LOGBOOK.md entries 32 and 33); not reviewed by a mathematician or a
statistician. Since those readings this paragraph alone was changed in this file (task
`sentence-fix`, LOGBOOK.md entry 33): no statement of the code.

What it does. It reads the analysis files of the sets (r4_analyse.py), the horizon tables of
N1, N2 and N3, the cost file and the config, and writes r4_conclusion.json and .md in the root
of the run: per form the pattern over the not-seen sets N1 and N2 with its sentence, the mark
for transfer, the combination sentence, the rule that the campaign names, the sentences of W,
C and K, the set sentences with the clause of the control check, the horizon part H1 to H4 and
the sentences of the cuts (PREPILOT_LOCK_ROUND4.md sections 6, 7, 10; LOGBOOK.md entry 27).
N3, K and U4 enter no pattern. It integrates nothing and reads no neighbour record.

Command (INTERFACE.md section 1):
    .env/bin/python -B experiments/137_round4_test/r4_conclude.py --config C --anchor A
Exit code 0 and a last line "conclusion: ..." mean done. The guards are those of r4_analyse.py.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import pathlib
import sys

if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. The round-4 analysis never unseals.")

import numpy as np  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import r4_stats as S  # noqa: E402
import r4_sentences as T  # noqa: E402
import r4_analyse as A  # noqa: E402

VERSION = "r4_conclude 1.2 (27 December 2026)"
NOT_SEEN = ("N1", "N2")
HORIZON_FAMILIES = ("N2", "N3")
# The lock fixes no sentence for an N1 horizon reading that its own conditions void.
N1_VOID = "Horizon, set N1, to 8,000 periods only: the registered conditions were not met (condition {letters}); no reading is given."


def by_plays(cfg):
    """{plays: set name} of the config (a rehearsal names its sets N1dev, ...)."""
    out = {}
    for name in cfg.get("order_of_sets") or list(cfg["sets"]):
        out[cfg["sets"][name]["plays"]] = name
    return out


def load_sets(cfg, root, anchor):
    """Per plays: {"name", "run", "why_not_run", "analysis"}. Stops when a set that was run has no
    analysis file, or one made under another anchor."""
    out = {}
    for plays, name in by_plays(cfg).items():
        run = root / name
        e = {"name": name, "run": True, "why_not_run": None, "analysis": None}
        if (run / "not_run.json").exists():
            nr = json.loads((run / "not_run.json").read_text())
            e.update({"run": False, "why_not_run": nr.get("why")})
        else:
            f = run / "analysis" / f"r4_analysis_{name}.json"
            if not f.exists():
                raise SystemExit(f"REFUSED: set {name} has no analysis file ({f}); the conclusion is made once, after the analysis of every set that was run")
            e["analysis"] = json.loads(f.read_text())
            got = (e["analysis"].get("inputs") or {}).get("anchor_sha256")
            if anchor is not None and got != anchor["sha256"]:
                raise SystemExit(f"REFUSED: the analysis of set {name} was made under another anchor")
            e["analysis_sha256"] = A.sha256(f)
        out[plays] = e
    return out


def form_info(cfg, entry, form):
    """The slots of one not-seen set for one form (lock section 6, PL-44)."""
    if not entry["run"]:
        if entry["why_not_run"] != "gate":
            raise SystemExit(f"REFUSED: set {entry['name']} was not run for the reason {entry['why_not_run']!r}; the lock fixes a "
                             "sentence only for a set that was not run because the criteria of the horseshoe gate were not met")
        crit = ((cfg["sets"][entry["name"]].get("gate") or {}).get("criterion_text"))
        if not crit:
            raise SystemExit("REFUSED: the gate of N1 was not met and sets.N1.gate.criterion_text is not entered in the config")
        # lock section 6 (PL-44): the slots are filled "as follows and by nothing else"
        why = T.criterion_text_problem(crit)
        if why:
            raise SystemExit("REFUSED: sets.N1.gate.criterion_text of the config does not have a form that lock section 6 fixes for "
                             f"the slot {{criterion}}: {why}")
        return {"class": "out", "word": "not run", "t2": None, "t3": None, "why_out": "gate", "criterion": crit, "excused": True}
    an = entry["analysis"]
    fb = an["forms"][form]
    un = an["uninformative"]
    info = {"class": fb["class"], "word": fb["word"], "t2": fb["T2"]["word"], "t3": (fb["T3"] or {}).get("word"),
            "why_out": None, "excused": bool(un["condition_1"] or un["condition_2"])}
    if fb["class"] == "out":
        if fb["word"] == "uninformative":
            info.update({"why_out": "uninformative", "why": un["why"][form]})
        else:
            info["why_out"] = "size"
    return info


# ---------------------------------------------------------------------------------------------
# the horizon part
# ---------------------------------------------------------------------------------------------
def _f(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return float("nan")


def read_horizon(run):
    """The horizon files of one set as lists of dicts (None where a file does not exist)."""
    import csv
    out = {}
    for key, name in (("table", "horizon_table.csv"), ("neighbours", "horizon_neighbours.csv"), ("curves", "share_curves_long.csv")):
        f = run / name
        out[key] = list(csv.DictReader(open(f))) if f.exists() else None
    f = run / "horizon_plan.json"
    out["plan"] = json.loads(f.read_text()) if f.exists() else None
    return out


def horizon_family(name, plays, hz, first_n, final):
    """Whole numbers of the conditions (a) to (d) of one family, its scored orbits with their
    change, and the per-orbit losses for H2 and H3. hz: the output of read_horizon."""
    mid = 8000
    out = {"set": name, "planned": int(first_n), "scored": 0, "L": 0, "E": 0, "R": 0, "C": 0, "d": 0, "orbits": [],
           "files_present": bool(hz["table"] is not None and hz["neighbours"] is not None)}
    if not out["files_present"]:
        out["letters"] = S.horizon_conditions(out["planned"], 0, 0, 0, 0, 0, 0)
        out["note"] = "the horizon tables of the set do not exist; no orbit is scored"
        return out
    rows = [r for r in hz["table"] if int(float(r["rank"])) < first_n]
    out["planned"] = max(len(rows), 0)
    nb = {}
    for r in hz["neighbours"]:
        nb.setdefault(r["orbit_id"], []).append(r)
    ids = {r["orbit_id"] for r in rows}
    for oid in ids:
        for r in nb.get(oid, []):
            r0, rf = r.get("regular_2000", ""), r.get(f"regular_{final}", "")
            if r0 != "" and rf != "" and int(float(r0)) == 1 and int(float(rf)) == 0:
                out["L"] += 1
                if r.get("energy_miss_final", "") != "" and int(float(r["energy_miss_final"])) == 1:
                    out["E"] += 1
            if r.get("rechecked", "") != "" and int(float(r["rechecked"])) == 1 and r.get("regular_final_recheck", "") != "" and rf != "":
                out["R"] += 1
                if int(float(r["regular_final_recheck"])) != int(float(rf)):
                    out["C"] += 1
            rm = r.get("regular_main_2000", "")
            if rm != "" and r0 != "" and int(float(rm)) != int(float(r0)):
                out["d"] += 1
    for r in rows:
        planned = r["planned"] not in ("", "0", "False", "false")
        complete = r["complete_long"] not in ("", "0", "False", "false")
        if not S.horizon_scored(planned, complete):
            continue
        out["scored"] += 1
        code0 = r.get("rho50_code_2000", "")
        if code0 == "" or int(float(code0)) != 0:
            out["scored_orbits_not_inside_their_planned_rungs_at_2000"] = out.get("scored_orbits_not_inside_their_planned_rungs_at_2000", 0) + 1
        rho0 = _f(r["rho50_2000"])
        later = [(_f(r[f"rho50_{h}"]), int(float(r[f"rho50_code_{h}"]))) for h in sorted({min(mid, final), final})]
        val, kind = S.horizon_change(rho0, later, _f(r["lowest_planned_rho"]), _f(r["top_planned_rho"]))
        first = second = inner_n = inner_k = 0
        for q in nb.get(r["orbit_id"], []):
            g = {h: (int(float(q[f"regular_{h}"])) if q.get(f"regular_{h}", "") != "" else None) for h in (2000, mid, final)}
            if None in g.values():
                continue
            first += int(g[2000] == 1 and g[mid] == 0) - int(g[2000] == 0 and g[mid] == 1)
            second += int(g[mid] == 1 and g[final] == 0) - int(g[mid] == 0 and g[final] == 1)
            n_in, k_in = S.h3([g[2000]], [g[final]], [_f(q["rho"])], [rho0])
            inner_n, inner_k = inner_n + n_in, inner_k + k_in
        out["orbits"].append({"id": r["orbit_id"], "rank": int(float(r["rank"])), "change": val, "kind": kind, "turns_band": r.get("turns_band", ""),
                              "first_step_net_loss": first, "second_step_net_loss": second, "inner_regular_2000": inner_n,
                              "inner_not_regular_final": inner_k, "rho50_2000": rho0, "rho50_final": later[-1][0], "code_final": later[-1][1],
                              "lowest_planned_rho": _f(r["lowest_planned_rho"]), "top_planned_rho": _f(r["top_planned_rho"]),
                              "P_R": _f(r.get("P_R", "")), "P_V": _f(r.get("P_V", ""))})
    out["letters"] = S.horizon_conditions(out["planned"], out["scored"], out["L"], out["E"], out["R"], out["C"], out["d"])
    return out


def h4_family(cfg, name, fam, hz, pred, ladder, final):
    """H4 of lock section 7: "T1, T2, T3 of both forms on the horizon orbits, radii at 2,000 and at
    32,000 periods side by side | no verdict". Evaluation 1 only. The near pairs are those among
    the planned rungs of each orbit; C0 and the opponents are refitted at each horizon."""
    ids = [o["id"] for o in fam["orbits"]]
    if not ids or hz["curves"] is None:
        return None
    ladder = np.asarray(ladder, float)
    pos = {i: k for k, i in enumerate(ids)}
    rows = pred.set_index("orbit_id").loc[ids].reset_index()
    spec = A.T3Spec(cfg["sets"][name]["t3"])
    out = {"orbits": len(ids), "note": "no verdict; evaluation 1; near pairs among the planned rungs of each orbit"}
    for h in (2000, final):
        share = np.full((len(ids), len(ladder)), np.nan)
        for r in hz["curves"]:
            if r["orbit_id"] in pos and int(float(r["horizon"])) == h:
                share[pos[r["orbit_id"]], int(float(r["rho_index"]))] = float(r["n_regular_v2"]) / float(r["n"])
        meas = ~np.isnan(share)
        key = "rho50_2000" if h == 2000 else "rho50_final"
        rho50 = np.array([o[key] for o in fam["orbits"]])
        code = np.array([0 if h == 2000 else o["code_final"] for o in fam["orbits"]])
        yes = np.where(meas, share >= S.LEVEL, False)
        near = meas & S.near_pairs(ladder, rho50)
        n_near = int(near.sum())
        c0 = S.c0_cut(ladder, yes, near)
        fake = S.Curves(ladder, np.where(meas, share, 0.0))
        fake.rho50, fake.code, fake.yes, fake.near = rho50, code, yes, near
        fake.n_near = near.sum(axis=1)
        opp = spec.opponent(fake, rows)
        e = {"near_pairs": n_near, "right_C0": int(c0["right"]), "opponent": opp["chosen"], "right_opponent": int(opp["right"]),
             "radii_inside_the_planned_rungs": int((code == 0).sum())}
        lows = np.array([o["lowest_planned_rho"] for o in fam["orbits"]])
        tops = np.array([o["top_planned_rho"] for o in fam["orbits"]])
        for f in S.FORMS:
            p = np.array([o[f"P_{f}"] for o in fam["orbits"]])
            xb = S.x_and_bounds(rho50, code, p, lows, tops)
            m_low, m_high = S.t1_medians(xb)
            k = int(S.pairs_right(ladder, yes, near, p).sum())
            e[f] = {"m_low": m_low, "m_high": m_high, "right": k,
                    "difference_to_C0": (k - c0["right"]) / n_near if n_near else None,
                    "difference_to_the_opponent": (k - opp["right"]) / n_near if n_near else None}
        out[str(h)] = e
    return out


def cut_3_applied(cfg, cost):
    """Was cut 3 (the horizon lists of N2 and N3 from 24 to 16 orbits each) applied, before the
    freeze (config) or after the main runs (cost file)?"""
    before = [int(c["cut"]) for c in (cfg.get("cost_rule") or {}).get("cuts_applied_before_the_freeze") or []]
    after = [int(i) for i in (cost or {}).get("cuts_applied_after_the_main_runs") or []]
    return 3 in before or 3 in after


def horizon_part(cfg, root, sets, cost):
    """Lock section 7 with LOGBOOK.md entry 27, decision 4."""
    import pandas as pd
    names = by_plays(cfg)
    seed = int(cfg["analysis"]["seed"])
    n_boot = int(cfg["analysis"]["n_boot"])
    first_n_cost = (cost or {}).get("horizon_first_n") or {}
    fams, data = {}, {}
    for plays in ("N1", "N2", "N3"):
        e = sets.get(plays)
        if e is None:
            continue
        name = e["name"]
        hcfg = cfg["sets"][name].get("horizon")
        if not e["run"] or not hcfg:
            fams[plays] = {"set": name, "planned": 0, "letters": "", "orbits": [], "not_run": True}
            continue
        sel = json.loads((root / name / "selection.json").read_text())
        plan = sel["effective_plan"]["sets"][name]
        first_n = int(plan.get("horizon_first_n") or 0)
        # cost_after_main.json of the run stages keys `horizon_first_n` by the set that is played
        # (N1, N2, N3), which in a rehearsal is not the name of the stand-in; both are accepted
        key = name if name in first_n_cost else plays
        if first_n_cost.get(key) is not None:
            first_n = min(first_n, int(first_n_cost[key]))
        first_n = min(first_n, len(sel.get("horizon_list") or []) if sel.get("horizon_list") is not None else first_n)
        final = int(hcfg["n_periods"])
        hz = read_horizon(root / name)
        data[plays] = (name, hz, final, sel)
        fams[plays] = horizon_family(name, plays, hz, first_n, final)
        fams[plays]["final_horizon"] = final
    out = {"conditions": {p: {k: v for k, v in f.items() if k != "orbits"} for p, f in fams.items()}}
    entering = [p for p in HORIZON_FAMILIES if p in fams and not fams[p].get("not_run") and fams[p]["planned"] > 0 and fams[p]["letters"] == ""]
    out["families_entering"] = [fams[p]["set"] for p in entering]
    out["left_out"] = {fams[p]["set"]: list(fams[p]["letters"]) for p in HORIZON_FAMILIES if p in fams and p not in entering}
    out["always_sentence"] = T.LOCK["H_always"]
    sentences = []
    if not entering:
        reasons = {p: (list(fams[p]["letters"]) if p in fams and fams[p]["letters"] else ["a"]) for p in HORIZON_FAMILIES}
        s = T.h_none_sentence(reasons)
        for p in HORIZON_FAMILIES:
            s = s.replace(f"set {p}:", f"set {fams[p]['set']}:") if p in fams else s
        out["uninformative"] = True
        out["sentence"] = s
        sentences.append(s)
    else:
        orbits = [(p, o) for p in entering for o in fams[p]["orbits"]]
        H = S.h1([o["change"] for _, o in orbits], [o["kind"] for _, o in orbits])
        def group(members):
            M, words = S.median_with_bounds([o["change"] for o in members], [o["kind"] for o in members])
            return M, len(members), words
        per_set = {fams[p]["set"]: group(fams[p]["orbits"]) for p in entering}
        per_band = {b: group([o for _, o in orbits if o["turns_band"] == b]) for b in ("20 to 40", "more than 40")}
        H["per_set"] = {k: {"M": v[0], "n": v[1], "M_words": v[2]} for k, v in per_set.items()}
        H["per_band"] = {k: {"M": v[0], "n": v[1], "M_words": v[2]} for k, v in per_band.items()}
        H["sentence"] = T.h1_sentence(H, [fams[p]["set"] for p in entering], per_set, per_band)
        H["sentence_source"] = T.H1_SOURCE
        H["word"] = "inside the registered limit" if H["met"] else "beyond the registered limit"
        out["H1"] = H
        H2 = S.h2([o["first_step_net_loss"] for _, o in orbits], [o["second_step_net_loss"] for _, o in orbits],
                  rng=np.random.default_rng([seed, 4]), n_boot=n_boot)
        H2["sentence"] = T.h2_sentence(H2)
        # lock section 10, "When": "With cut 3 the H2 sentence says in advance that 'not decided' is
        # the likely word." The lock fixes no words for it; the sentence OWN["H2_cut_3"] follows
        # the H2 sentence whenever cut 3 was applied, whatever the word of H2.
        H2["cut_3_applied"] = cut_3_applied(cfg, cost)
        if H2["cut_3_applied"]:
            H2["sentence_of_cut_3"] = T.OWN["H2_cut_3"]
        out["H2"] = H2
        n3, k3 = sum(o["inner_regular_2000"] for _, o in orbits), sum(o["inner_not_regular_final"] for _, o in orbits)
        out["H3"] = {"n": n3, "k": k3, "sentence": T.h3_sentence(n3, k3)}
        out["H4"] = {}
        for p in entering:
            name, hz, final, sel = data[p]
            pred = pd.read_csv(root / name / "predictions.csv", dtype=str, keep_default_na=False)
            out["H4"][name] = A.jsonable(h4_family(cfg, name, fams[p], hz, pred, sel["ladder"]["rho_ladder"], final))
        sentences += [H["sentence"], H2["sentence"]] + ([H2["sentence_of_cut_3"]] if H2["cut_3_applied"] else []) + [out["H3"]["sentence"]]
        # lock section 7: "A family is left out of H1 to H4, and named". The lock fixes a sentence
        # for the case that no family enters; a family that is left out while the other enters
        # is named by the sentence OWN["H_left_out"], built from the lock's fragment.
        named = [(fams[p]["set"], fams[p]["letters"]) for p in HORIZON_FAMILIES if p in fams and p not in entering and fams[p]["letters"]]
        if named:
            out["left_out_sentence"] = T.fill(T.OWN["H_left_out"], {"{reasons}": "; ".join(
                T.fill(T.LOCK["H_reason"], {"{S}": n, "{letters}": ", ".join(letters)}) for n, letters in named)})
            sentences.append(out["left_out_sentence"])
    # N1, to 8,000 periods only
    if "N1" in fams:
        f1 = fams["N1"]
        if f1.get("not_run") or f1["planned"] == 0:
            out["N1"] = {"read": False, "why": "no horizon list of N1 was run"}
        elif f1["letters"]:
            s = T.fill(N1_VOID, {"{letters}": ", ".join(f1["letters"])})
            out["N1"] = {"read": False, "letters": list(f1["letters"]), "sentence": s}
            sentences.append(s)
        else:
            H = S.h1([o["change"] for o in f1["orbits"]], [o["kind"] for o in f1["orbits"]])
            H["sentence"] = T.h_n1_sentence(H)
            if f1["set"] != "N1":
                H["sentence"] = H["sentence"].replace("set N1", f"set {f1['set']}")
            out["N1"] = {"read": True, **H}
            sentences.append(H["sentence"])
    sentences.append(T.LOCK["H_always"])
    out["sentences"] = sentences
    out["orbits"] = {fams[p]["set"]: fams[p]["orbits"] for p in fams}
    return out


# ---------------------------------------------------------------------------------------------
# the conclusion
# ---------------------------------------------------------------------------------------------
def conclude(cfg, root, sets, cost=None, with_horizon=True):
    """The conclusion from the analysis files in memory. sets: the output of load_sets."""
    res = {"version": VERSION, "stats_version": S.VERSION, "sentences_version": T.VERSION}
    res["sets"] = {}
    for plays, e in sets.items():
        d = {"set": e["name"], "plays": plays, "run": e["run"], "why_not_run": e["why_not_run"]}
        an = e["analysis"]
        if an is not None:
            d["uninformative"] = {k: an["uninformative"][k] for k in ("condition_1", "condition_2", "condition_3", "why")}
            if "forms" in an:
                d["forms"] = {f: {"word": an["forms"][f]["word"], "class": an["forms"][f]["class"],
                                  "T1": an["forms"][f]["T1"]["word"], "T2": an["forms"][f]["T2"]["word"],
                                  "T3": (an["forms"][f]["T3"] or {}).get("word")} for f in S.FORMS}
            d["same_radius_on_every_deciding_orbit"] = an.get("same_radius_on_every_deciding_orbit")
        res["sets"][e["name"]] = d
    res["same_radius_on_every_deciding_orbit"] = {e["name"]: (e["analysis"] or {}).get("same_radius_on_every_deciding_orbit") for e in sets.values()}

    # ---- the control check and its clause ---------------------------------------------------
    k = sets.get("K")
    kw = {}
    for f in S.FORMS:
        if k is None or not k["run"] or k["analysis"] is None:
            kw[f] = "uninformative"
        else:
            kw[f] = k["analysis"]["control"][f]["word"]
    res["control_clauses"] = {f: {"control_word": kw[f], "clause": T.k_clause(kw[f])} for f in S.FORMS}

    # ---- set sentences ----------------------------------------------------------------------
    res["sentences_of_the_sets"] = {}
    for plays in ("N1", "N2", "N3"):
        e = sets.get(plays)
        if e is None:
            continue
        if not e["run"]:
            info = form_info(cfg, e, "R")
            res["sentences_of_the_sets"][e["name"]] = T.fill(T.OWN["not_run_gate"], {"{criterion}": info["criterion"]}).replace("Set N1", f"Set {e['name']}")
            continue
        s = e["analysis"]["sentences"]
        if s.get("set_parts"):
            res["sentences_of_the_sets"][e["name"]] = T.join_set_sentence(s["set_parts"], {f: res["control_clauses"][f]["clause"] for f in S.FORMS},
                                                                         s["set_parts"].get("cap"))
        else:
            res["sentences_of_the_sets"][e["name"]] = s["set"]
    # lock section 4.3, "Every set: ...": printed once here, after the sentences of the sets
    res["every_set_sentence"] = T.EVERY_SET_SENTENCE
    res["W"] = {e["name"]: {"word": e["analysis"]["W"]["word"], "sentence": e["analysis"]["sentences"]["W"],
                            "bins_sentence": e["analysis"]["sentences"].get("W_bins")} for e in sets.values() if e["analysis"] is not None}
    for key, plays in (("C", "U4"), ("K", "K")):
        e = sets.get(plays)
        if e is not None and e["analysis"] is not None:
            block = e["analysis"]["C"] if key == "C" else {f: e["analysis"]["control"][f]["word"] for f in S.FORMS}
            res[key] = {"set": e["name"], "word": block["word"] if key == "C" else block, "sentence": e["analysis"]["sentences"][key]}
        elif e is not None:
            res[key] = {"set": e["name"], "word": "not run", "why": e["why_not_run"]}

    # ---- patterns, mark, combination ---------------------------------------------------------
    missing = [p for p in NOT_SEEN if p not in sets]
    if missing:
        raise SystemExit(f"REFUSED: the config holds no set that plays {missing}")
    res["patterns"], res["mark"] = {}, {}
    infos = {}
    for f in S.FORMS:
        infos[f] = {p: form_info(cfg, sets[p], f) for p in NOT_SEEN}
        letter = S.pattern_of(infos[f]["N1"]["class"], infos[f]["N2"]["class"])
        res["patterns"][f] = {"letter": letter, "name": S.PATTERN_NAMES[letter], "classes": {p: infos[f][p]["class"] for p in NOT_SEEN},
                              "sentence": T.pattern_sentence(letter, f, infos[f])}
        mark = S.mark_of({p: infos[f][p]["class"] for p in NOT_SEEN}, {p: infos[f][p]["excused"] for p in NOT_SEEN})
        mark["sets_excused"] = {p: ("gate" if infos[f][p]["why_out"] == "gate" else "uninformative by condition 1 or 2")
                                for p in NOT_SEEN if infos[f][p]["excused"]}
        res["mark"][f] = mark
    case, named = S.combination_of(res["mark"]["R"]["reached"], res["mark"]["V"]["reached"])
    reached = res["mark"]["V"] if res["mark"]["V"]["reached"] else res["mark"]["R"]
    res["combination"] = {"case": case,
                          "sentence": T.combination_sentence(case, reached["sets"], reached["one_family_only"],
                                                             res["patterns"]["R"]["letter"], res["patterns"]["V"]["letter"]),
                          "always_sentence": T.LOCK["two_forms"]}
    res["named_rule"] = named

    # ---- cuts --------------------------------------------------------------------------------
    cuts = []
    # the ceiling that the cuts were decided against: that of the config (LOGBOOK.md entry 28,
    # decision 1: 240 CPU hours). A cost file of the run stages must name the same ceiling, and
    # the fixed cut sentence names it too (lock section 10, PL-66).
    ceiling = float((cfg.get("cost_rule") or {}).get("ceiling_cpu_hours", T.CUT_CEILING_IN_THE_TEMPLATE))
    if cost and cost.get("ceiling_cpu_hours") is not None and float(cost["ceiling_cpu_hours"]) != ceiling:
        raise SystemExit(f"STOPPED: cost_after_main.json names the ceiling {cost['ceiling_cpu_hours']} and the config {ceiling}; "
                         "the cut sentences can not be written")
    n_cuts = len((cfg.get("cost_rule") or {}).get("cuts_applied_before_the_freeze") or []) + len((cost or {}).get("cuts_applied_after_the_main_runs") or [])
    if n_cuts and ceiling != float(T.CUT_CEILING_IN_THE_TEMPLATE):
        raise SystemExit(f"STOPPED: the config names the ceiling {ceiling} and the fixed cut sentence {T.CUT_CEILING_IN_THE_TEMPLATE}; "
                         "the cut sentences can not be written")
    for c in (cfg.get("cost_rule") or {}).get("cuts_applied_before_the_freeze") or []:
        cuts.append({"cut": int(c["cut"]), "when": "before the freeze", "projected_cpu_hours": float(c["projected_cpu_hours"]),
                     "sentence": T.cut_sentence(c["cut"], "before the freeze", c["projected_cpu_hours"], ceiling)})
    if cost:
        # The run stages write one step per state of the plan: steps[0] before any cut of the
        # second decision point, then one step after each cut, each with the list
        # `cuts_applied_after_the_main_runs` so far and its `terms`. {h} of the cut sentence is
        # the projection at which the cut was applied: that of the step before the cut, which
        # was above the ceiling. (The first version of this script looked for a key `cut` that
        # the run stages do not write and then printed the projection after the last cut.)
        steps = cost.get("steps") or []
        for i in cost.get("cuts_applied_after_the_main_runs") or []:
            h = None
            for j, st in enumerate(steps if isinstance(steps, list) else []):
                done = (st.get("cuts_applied_after_the_main_runs") or []) if isinstance(st, dict) else []
                if j > 0 and done and done[-1] == i:
                    h = ((steps[j - 1].get("terms") or {}).get("projection"))
            if h is None:
                raise SystemExit(f"STOPPED: cost_after_main.json names cut {i} as applied after the main runs and holds no step "
                                 "before it with a projection; the cut sentence can not be filled")
            cuts.append({"cut": int(i), "when": "after the main runs", "projected_cpu_hours": h,
                         "sentence": T.cut_sentence(i, "after the main runs", h, ceiling)})
    res["cuts"] = cuts
    if with_horizon:
        res["horizon"] = horizon_part(cfg, root, sets, cost)
    return res


def mark_conclusion(res, mark):
    """A rehearsal: the mark before every sentence of the conclusion (in place). Sentences that
    come marked from the analysis of a set keep the mark of their set."""
    m = lambda x: T.marked(x, mark)   # noqa: E731
    for f in S.FORMS:
        res["patterns"][f]["sentence"] = m(res["patterns"][f]["sentence"])
    res["combination"]["sentence"] = m(res["combination"]["sentence"])
    res["combination"]["always_sentence"] = m(res["combination"]["always_sentence"])
    res["sentences_of_the_sets"] = {k: m(v) for k, v in res["sentences_of_the_sets"].items()}
    res["every_set_sentence"] = m(res.get("every_set_sentence"))
    for w in res["W"].values():
        w["sentence"], w["bins_sentence"] = m(w["sentence"]), m(w.get("bins_sentence"))
    for key in ("C", "K"):
        if key in res and res[key].get("sentence"):
            res[key]["sentence"] = m(res[key]["sentence"])
    for c in res.get("cuts") or []:
        c["sentence"] = m(c["sentence"])
    hz = res.get("horizon")
    if hz:
        hz["sentences"] = [m(x) for x in hz["sentences"]]
        for key in ("sentence", "always_sentence", "left_out_sentence"):
            if hz.get(key):
                hz[key] = m(hz[key])
        for key in ("H1", "H2", "H3", "N1"):
            if isinstance(hz.get(key), dict) and hz[key].get("sentence"):
                hz[key]["sentence"] = m(hz[key]["sentence"])
        if isinstance(hz.get("H2"), dict) and hz["H2"].get("sentence_of_cut_3"):
            hz["H2"]["sentence_of_cut_3"] = m(hz["H2"]["sentence_of_cut_3"])
    res["rehearsal_mark"] = mark
    return res


def to_markdown(res, mark=None):
    L = []
    if mark:
        L += [mark, ""]
    L += ["# Round 4: the conclusion of the test", "",
          f"Script {res['version']}; statistics {res['stats_version']}; sentences {res['sentences_version']}. The verdicts are those of the script; "
          "a conclusion is final only after the independent recomputation.", "",
          "## Sets", "", "| Set | Run | Form R: word (class) | Form V: word (class) |", "|---|---|---|---|"]
    for name, d in res["sets"].items():
        fr = d.get("forms") or {}
        cell = lambda f: f"{fr[f]['word']} ({fr[f]['class']})" if f in fr else "-"   # noqa: E731
        L.append(f"| {name} | {'yes' if d['run'] else 'no: ' + str(d['why_not_run'])} | {cell('R')} | {cell('V')} |")
    L += ["", "## Patterns over the not-seen sets N1 and N2", ""]
    for f in S.FORMS:
        p = res["patterns"][f]
        L += [f"Form {f}: pattern {p['letter']}, {p['name']}; mark for transfer {'reached' if res['mark'][f]['reached'] else 'not reached'}.", "", p["sentence"], ""]
    L += ["## Combination", "", f"Case: {res['combination']['case']}; rule that the campaign names: {res['named_rule']}.", "",
          res["combination"]["sentence"], "", res["combination"]["always_sentence"], ""]
    L += ["## Sentences of the sets", ""]
    for name, s in res["sentences_of_the_sets"].items():
        L += [s, ""]
    if res.get("every_set_sentence"):
        L += [res["every_set_sentence"], ""]
    L += ["## W, C, K", ""]
    for name, w in res["W"].items():
        L += [w["sentence"], ""]
        if w.get("bins_sentence"):
            L += [w["bins_sentence"], ""]
    for key in ("C", "K"):
        if key in res and res[key].get("sentence"):
            L += [res[key]["sentence"], ""]
    if res.get("cuts"):
        L += ["## Cuts", ""] + [c["sentence"] or f"cut {c['cut']} ({c['when']})" for c in res["cuts"]] + [""]
    hz = res.get("horizon")
    if hz:
        L += ["## Horizon part (no horizon outcome enters a set verdict)", "",
              f"Families that enter: {hz['families_entering'] or 'none'}; left out: {hz['left_out'] or 'none'}; whole numbers of the conditions: `{json.dumps(A.jsonable(hz['conditions']))}`", ""]
        if "H1" in hz:
            L += [f"H1 sentence: {hz['H1']['sentence_source']}", ""]
        for s in hz["sentences"]:
            L += [s, ""]
        if hz.get("H4"):
            L += [f"H4 (no verdict): `{json.dumps(A.jsonable(hz['H4']))}`", ""]
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Round 4: the conclusion of the test.")
    ap.add_argument("--config", required=True)
    ap.add_argument("--anchor", help="SHA-256 of seals_anchor.json (needed except for made-up tables)")
    ap.add_argument("--root", help="made-up tables only: the folder that holds the sets")
    a = ap.parse_args(argv)
    cfg, cfg_path = A.load_config(a.config)
    phase = cfg["phase"]
    A.check_registered(cfg)
    root, freeze = A.resolve_root(cfg, cfg_path, a.root)
    anchor = A.check_anchor(root, a.anchor, cfg_path, freeze, phase)
    sets = load_sets(cfg, root, anchor)
    if phase == "test":
        # the plan in force stands in every selection.json; the first set that was run gives it
        first = next((e["name"] for e in sets.values() if e["run"]), None)
        if first is not None:
            A.refuse_missing_simulation_entries(cfg, json.loads((root / first / "selection.json").read_text())["effective_plan"], phase)
    f = root / "cost_after_main.json"
    cost = json.loads(f.read_text()) if f.exists() else None
    res = conclude(cfg, root, sets, cost)
    if phase == "development_rehearsal":
        mark_conclusion(res, T.rehearsal_mark(A.stand_ins_of(cfg)))
    res["manifest_sha256"] = freeze.get("manifest_sha256")
    res["anchor_sha256"] = anchor["sha256"] if anchor else None
    res["seals"] = (anchor or {}).get("seals")
    res["analysis_files_sha256"] = {e["name"]: e.get("analysis_sha256") for e in sets.values()}
    res["script_sha256"] = {rel.rsplit("/", 1)[1]: A.sha256(A.ROOT / rel) for rel in A.ANALYSIS_FILES if (A.ROOT / rel).exists()}
    what = A.WHAT.get(phase)
    obj = A.jsonable(res)
    if what:
        obj = {"what_this_is": what, **obj}
    (root / "r4_conclusion.json").write_text(json.dumps(obj, indent=1) + "\n")
    (root / "r4_conclusion.md").write_text(to_markdown(obj, mark=what))
    print(f"written: {root / 'r4_conclusion.json'}")
    print(f"written: {root / 'r4_conclusion.md'}")
    print(f"conclusion: form R: pattern {res['patterns']['R']['letter']}; form V: pattern {res['patterns']['V']['letter']}; "
          f"combination: {res['combination']['case']}; named rule: {res['named_rule']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
