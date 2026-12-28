"""Round 4, experiment 133: the ladder rule (first lock, section 9.1), applied to the pilot
outcomes. Purely mechanical.

STATUS ON 27 DECEMBER 2026: DEVELOPMENT PHASE of round 4, before the round-4 freeze. Run on
development orbits only so far (rehearsal).

    .env/bin/python -B experiments/133_round4_pilot/p4_ladder.py            (after the pilots of N1, N2, N3)

Input, per family: for each in-scope pilot orbit (N2: not hierarchical) that has a result at every
one of its planned pilot neighbours, the measured radius rho_50 and its code (0, -1, +1) by the
frozen rfi.neighbourhood.regular_radius, read at 2,000 periods under label A (label v2 as frozen)
on the pilot ladder with 16 neighbours per rung. A pilot orbit with a planned neighbour without a
result is left out and counted.

The rule, in the seven steps of the lock:
    1. Grid g_j = 10^(-j/4) rounded to three significant digits, j = 1 .. 24 (0.562 down to 1e-06).
       The pilot ladder is all 24 values.
    2. I = the radii with code 0. If I is empty, the test ladder is the pilot ladder; the rule ends.
    3. a = the smallest and b = the largest value of I.
    4. Lowest rung: 1e-06 if any pilot radius has code -1; otherwise the largest g_j with
       g_j <= a / 10; if there is none, 1e-06.
    5. Top rung: 0.562 if any pilot radius has code +1; otherwise the smallest g_j with
       g_j >= b x 10^0.75; if there is none, 0.562.
    6. The test ladder is every g_j from the lowest rung to the top rung, both included.
    7. Comparisons in double precision on the rounded grid values. No other quantity enters.

Printed with no effect on the ladder: the radii and codes; per rung the median level shift of the
pilot draws (the draws of the in-scope pilot orbits that enter the rule), and the lowest rung at
which it exceeds 0.05.

What this script computes on a pilot orbit: share per rung, rho_50 with its code, medians of the
level shift. Nothing else (first lock, section 8.2): no candidate radius, no prediction, no
comparison with one. If the gate is not met, set N1 is not run and gets no ladder.

Output: ladder_result.json and LADDER_RESULT.md in the output folder of the mode.
"""
from __future__ import annotations

import argparse
import json
import sys

import numpy as np

import p4_lib as PL

SCRIPT = "p4_ladder.py"
EXECUTED = [PL.HERE / n for n in ("p4_lib.py", "p4_ladder.py")]
GRID = tuple(sorted(PL.GRID_AS_LOCKED))          # going up: 1e-06 ... 0.562


def ladder_rule(radii, codes):
    """Steps 2 to 7 of section 9.1. radii, codes: one pair per in-scope pilot orbit that is
    complete. Returns {"ladder": [...], and the numbers the rule used}."""
    radii = [float(r) for r in radii]
    codes = [int(c) for c in codes]
    if len(radii) != len(codes) or any(c not in (0, -1, 1) for c in codes):
        raise ValueError("one code of 0, -1 or +1 per radius")
    inside = [r for r, c in zip(radii, codes) if c == 0]
    out = {"n_radii": len(radii), "n_code_0": len(inside), "n_code_minus_1": codes.count(-1), "n_code_plus_1": codes.count(1),
           "a": None, "b": None, "a_over_10": None, "b_times_10_to_0.75": None}
    if not inside:
        out.update({"lowest_rung": GRID[0], "top_rung": GRID[-1], "ladder": list(GRID),
                    "how": "step 2: no pilot radius lies inside the pilot ladder; the test ladder is the pilot ladder"})
        return out
    a, b = min(inside), max(inside)
    lo_bound, hi_bound = a / 10.0, b * 10.0 ** 0.75
    out.update({"a": a, "b": b, "a_over_10": lo_bound, "b_times_10_to_0.75": hi_bound})
    if -1 in codes:
        lowest, how_lo = GRID[0], "step 4: a pilot radius has code -1"
    else:
        below = [g for g in GRID if g <= lo_bound]
        lowest = max(below) if below else GRID[0]
        how_lo = "step 4: the largest grid value at most a / 10" if below else "step 4: no grid value is at most a / 10"
    if 1 in codes:
        top, how_hi = GRID[-1], "step 5: a pilot radius has code +1"
    else:
        above = [g for g in GRID if g >= hi_bound]
        top = min(above) if above else GRID[-1]
        how_hi = "step 5: the smallest grid value at least b x 10^0.75" if above else "step 5: no grid value is at least b x 10^0.75"
    out.update({"lowest_rung": lowest, "top_rung": top, "ladder": [g for g in GRID if lowest <= g <= top],
                "how": how_lo + "; " + how_hi})
    return out


def family_ladder(mode, family):
    """The ladder of one family from its pilot records, or the reason why there is none."""
    plan_path = mode.path(family, "plan.json")
    if not plan_path.exists():
        return {"family": family, "ladder": None, "why": "no pilot of this family has been started"}
    plan_file = json.loads(plan_path.read_text())
    pl = plan_file["plan"]
    N = int(pl["n_periods"])
    gate_family = PL.REHEARSAL_FAMILY if mode.rehearsal else "N1"
    if family == gate_family and not mode.rehearsal:
        for base in ("gate_result.json", "gate_b16_result.json"):
            f = mode.path(family, base)
            if not f.exists():
                return {"family": family, "ladder": None, "why": f"{base} does not exist yet: the gate of N1 is not decided"}
            if not json.loads(f.read_text()).get("gate_met"):
                return {"family": family, "ladder": None,
                        "why": f"the gate is not met ({base}): set N1 is not run and gets no ladder"}
    if not PL.stage_ended(mode, family, "pilot", "main"):
        return {"family": family, "ladder": None, "why": "the main stage of the pilot of this family has not ended"}
    prep = {r["id"]: r for r in PL.read_jsonl(mode.path(family, "prep.jsonl")) if r.get("status") == "ok"}
    main = PL.records_by_id(mode.path(family, "neighbours.jsonl"))
    ladder = [float(x) for x in pl["ladder"]]
    in_scope = [o["id"] for o in plan_file["orbits"] if o["role"] == "in_scope"]
    rows, left_out, used_recs = [], [], []
    for oid in in_scope:
        ids = PL.planned_ids(oid, "pilot", ladder, pl["n_neighbours"])
        recs = [main.get(j) for j in ids]
        bad = [j for j, r in zip(ids, recs) if r is None or r.get("status") == "error" or r.get("linear_error")
               or PL.missing_label_fields(r, N)]
        if oid not in prep or bad:
            left_out.append({"id": oid, "planned_neighbours_without_a_result": len(bad) if oid in prep else len(ids)})
            continue
        curve = PL.share_curve(recs, ladder, float(prep[oid]["mu"]), N)
        r50, code = PL.rho50_coded([c["rho"] for c in curve], [c["share"] for c in curve])
        rows.append({"id": oid, "rho_50": r50, "code": code, "share_per_rung": [c["share"] for c in curve]})
        used_recs += recs
    rule = ladder_rule([r["rho_50"] for r in rows], [r["code"] for r in rows])
    shifts = []
    for j, rho in enumerate(ladder):
        s = [float(r["level_shift"]) for r in used_recs if int(r["rho_index"]) == j and r.get("level_shift") is not None]
        shifts.append({"rho": rho, "draws": len(s), "median_level_shift": float(np.median(s)) if s else None})
    over = [s["rho"] for s in shifts if s["median_level_shift"] is not None and s["median_level_shift"] > PL.LARGE_SHIFT]
    return {"family": family, "horizon_periods": N, "pilot_ladder": ladder,
            "pilot_plan_is_the_registered_plan": bool(pl.get("registered_size")),
            "in_scope_pilot_orbits": len(in_scope), "orbits_that_enter_the_rule": len(rows),
            "orbits_left_out_with_a_planned_neighbour_without_a_result": left_out,
            "radii": rows, "rule": rule, "ladder": rule["ladder"], "rungs": len(rule["ladder"]),
            "printed_with_no_effect_on_the_ladder": {
                "median_level_shift_per_rung": shifts,
                "lowest_rung_at_which_the_median_level_shift_exceeds_0.05": min(over) if over else None}}


def markdown(mode, res):
    L = [mode.md_head("The ladder rule applied to the pilot outcomes")]
    L.append(f"Written {PL.utc_now()} by `{SCRIPT}`. Rule: first lock, section 9.1. Grid: 10^(-j/4) rounded to three significant "
             "digits, j = 1 to 24.\n\n")
    for fam in res["families"]:
        L.append(f"## Family {fam['family']}\n\n")
        if fam.get("ladder") is None:
            L.append(f"No ladder: {fam['why']}.\n\n")
            continue
        r = fam["rule"]
        L.append(f"- In-scope pilot orbits: {fam['in_scope_pilot_orbits']}; with a result at every planned neighbour: "
                 f"{fam['orbits_that_enter_the_rule']}; left out: {len(fam['orbits_left_out_with_a_planned_neighbour_without_a_result'])}.\n")
        L.append(f"- Radii with code 0: {r['n_code_0']}; code -1: {r['n_code_minus_1']}; code +1: {r['n_code_plus_1']}.\n")
        if r["a"] is not None:
            L.append(f"- a = {r['a']:.6g}, b = {r['b']:.6g}; a / 10 = {r['a_over_10']:.6g}; b x 10^0.75 = {r['b_times_10_to_0.75']:.6g}.\n")
        L.append(f"- How: {r['how']}.\n")
        L.append(f"- **Test ladder of {fam['family']}: {fam['rungs']} rungs, from {r['lowest_rung']:g} to {r['top_rung']:g}:** "
                 + ", ".join("%g" % g for g in fam["ladder"]) + ".\n\n")
        L.append("| Pilot orbit | rho_50 | code |\n|---|---|---|\n")
        for row in fam["radii"]:
            L.append(f"| `{row['id']}` | {row['rho_50']:.6g} | {row['code']:+d} |\n")
        p = fam["printed_with_no_effect_on_the_ladder"]
        L.append("\nMedian level shift of the pilot draws per rung (no effect on the ladder):\n\n| Rung | Draws | Median level shift |\n|---|---|---|\n")
        for s in p["median_level_shift_per_rung"]:
            m = s["median_level_shift"]
            L.append(f"| {s['rho']:g} | {s['draws']} | {('%.3g' % m) if m is not None else 'no draw'} |\n")
        low = p["lowest_rung_at_which_the_median_level_shift_exceeds_0.05"]
        L.append(f"\nLowest rung at which the median level shift exceeds 0.05: {('%g' % low) if low is not None else 'none'}.\n\n")
    L.append("No candidate radius and no prediction was computed or compared. Level shifts move no rung.\n")
    return "".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Round 4: the ladder rule on the pilot outcomes (experiment 133)")
    ap.add_argument("--rehearsal-dev", action="store_true")
    ap.add_argument("--out", default=None, help="rehearsal only: another output folder")
    a = ap.parse_args(argv)
    mode = PL.Mode(a.rehearsal_dev, a.out)
    ids = []
    for fam in mode.families():
        f = mode.path(fam, "plan.json")
        if f.exists():
            ids += [o["id"] for o in json.loads(f.read_text())["orbits"]]
    guard = PL.guard(mode, EXECUTED, ids)
    res = {"script": SCRIPT, "written": PL.utc_now(), "guard": guard, "grid": list(GRID),
           "families": [family_ladder(mode, fam) for fam in mode.families()]}
    PL.write_json(mode.top("ladder_result.json"), mode.stamp(res))
    md = markdown(mode, res)
    PL.write_text(mode.top("LADDER_RESULT.md"), md)
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
