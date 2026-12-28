"""Item 7, addition (and 8.6 "an orbit added to or removed from a set by hand"): the selection
rule of protocol 6.1 replayed on the groups that selection.json holds for the walked candidates.
Quotas and search limits are read from Appendix A of the protocol. The groups themselves (the
labels and scope flags of stage 1) are not recomputed here. Read-only."""
import json
import re

from common import ROOT, SETS, TEST, write_out

appA = (ROOT / "PROTOCOL_ROUND3.md").read_text()
appA = appA[appA.index("## Appendix A."):appA.index("## Appendix B.")]
out, problems = {}, []
for s in SETS:
    sel = json.loads((TEST / s / "selection.json").read_text())
    ent = sel["entries"]
    line = re.search(r"^set " + re.escape(s) + r": 32 neighbours per rung; .*$", appA, re.M).group(0)
    if "measured groups" in line:      # set A: fixed list
        groups = re.search(r"measured groups (.*)$", line).group(1).split(", ")
        want = [e["id"] for e in ent if e["group"] in groups]
        stop = len(ent) - 1
        rule = {"fixed_list_measured_groups": groups}
        n_cand = sel["n_candidates"]
        ok_stop = len(ent) == n_cand
    else:
        quota = {m.group(1): int(m.group(2)) for m in re.finditer(r"(in_scope|short_horizon|linearly_unstable) (\d+)", line.split("quota ")[1].split(";")[0])}
        limit = {m.group(1): int(m.group(2)) for m in re.finditer(r"search limit (\w+) (\d+)", line)}
        taken = {g: [] for g in quota}
        stop = None
        for i, e in enumerate(ent):
            g = e["group"]
            if g in quota and len(taken[g]) < quota[g]:
                taken[g].append(e["id"])
            # every quota full, where a group with a search limit N is waited for only among the earliest N candidates
            if all(len(taken[q]) >= quota[q] or (q in limit and i + 1 >= limit[q]) for q in quota):
                stop = i
                break
        want = [e["id"] for e in ent if any(e["id"] in taken[g] for g in taken)]
        rule = {"quota": quota, "search_limit": limit, "taken": {g: len(v) for g, v in taken.items()}}
        ok_stop = (stop == len(ent) - 1) or (stop is None and len(ent) == sel["n_candidates"])
    got = [e["id"] for e in ent if e["selected"]]
    r = {"appendix_A_line": line, "rule": rule, "walked": len(ent), "index_at_which_my_replay_stops (from 0)": stop,
         "walk_in_selection_json_ends_where_my_replay_stops": ok_stop, "selected_in_selection_json": len(got), "selected_by_my_replay": len(want),
         "the_same_orbits_in_the_same_order": got == want,
         "config_quota_in_selection_json": sel.get("quota"), "config_search_limits_in_selection_json": sel.get("search_limits")}
    if not (ok_stop and got == want):
        problems.append({"set": s, **r})
    if "quota" in rule and (sel.get("quota") != rule["quota"] or (sel.get("search_limits") or {}) != rule["search_limit"]):
        problems.append({"set": s, "what": "quota or search limit of selection.json differs from Appendix A", "selection": [sel.get("quota"), sel.get("search_limits")], "appendix": rule})
    out[s] = r
    print(s, json.dumps({k: v for k, v in r.items() if k != "appendix_A_line"}))
# ---- the walked candidates are the registered lists, in their order, with none added or left out
lists = {}
A = json.loads((ROOT / "results/102_round3_sets/A_candidates.json").read_text())
lists["A"] = [i for st in ("st1", "st2", "st3", "st4", "un1", "un2", "un3", "un4", "un5") for i in A["strata"][st]["proposed_sample"]]
lists["D"] = json.loads((ROOT / "results/102_round3_sets/D_candidates.json").read_text())["candidates_in_draw_order"]
lists["C2"] = json.loads((ROOT / "results/110_round3_test/sets/C2_candidates.json").read_text())["candidates_in_draw_order"]
for s in SETS:
    walked = [e["id"] for e in json.loads((TEST / s / "selection.json").read_text())["entries"]]
    if s in lists:
        if s == "A":
            ok = sorted(walked) == sorted(lists[s])
            how = f"the 223 ids of key proposed_sample of the strata of A_candidates.json, as a set (same order: {walked == lists[s]})"
        else:
            ok = walked == lists[s][:len(walked)]
            how = f"the earliest {len(walked)} of the {len(lists[s])} ids of candidates_in_draw_order"
    else:
        nums = [int(re.search(r"T(\d+)$", i).group(1)) for i in walked]
        ok = nums == list(range(len(walked)))
        how = f"the generator's test ids T0 to T{len(walked) - 1} in order, none left out (no candidate dropped by an exclusion list)"
    out[s]["walked_candidates_are"] = how
    out[s]["walked_candidates_equal_the_registered_list"] = ok
    print(s, "walked =", how, "->", ok)
    if not ok:
        problems.append({"set": s, "what": "walked candidates differ from the registered list", "how": how})
out["problems"] = problems
write_out("s7b_selection_rule.json", json.dumps(out, indent=1) + "\n")
print("PROBLEMS", len(problems))
for p in problems:
    print(json.dumps(p)[:800])
