"""Round 4, experiment 131 (families), step 2: labels and scope flags of the candidates of a list.

DEVELOPMENT PHASE, before the round-4 freeze. ALLOWED BEFORE THE FREEZE BY LOGBOOK.md entry 25,
decision 8 ("counting the in-scope candidates of every test list to size the lists"); the
selection is then not blind in its length (results/131_round4_families/SELECTION_NOT_BLIND.md).

Which records are labelled (LOGBOOK.md entry 26, decision 1): a record is used if it closes to
1e-12 AFTER the frozen preparation. Every built record of a list goes through the blind chain:
the block `records` of the list file (generated closure error at most 1e-12) and the block
`not_closed` (generated closure error above it). The frozen preparation takes a record of the
first block as it is and attempts its own refinement on a record of the second block.

For every record that meets the bound after the frozen preparation: the verdict of the frozen
labeller A (linearly stable / linearly unstable / undecided) with its margin, the stability
angles and Krein signs, the twist status with its error estimates, the number of circuits K, the
scope flags of PROTOCOL_ROUND3.md section 4 at 2,000 periods (with the turns of both rhythms),
the largest multiplier modulus, and the integration steps per period (r4f_lib.blind_row: the
blind chain of the scout "families" and of experiment 114). For set N2 also the hierarchy flag
(n2_hierarchy.py). A record that does not meet the bound after the frozen preparation keeps the
group "not_closed" and gets NO label: only its closure error before and after the preparation
and the record of the refinement leave the worker (r4f_lib.NOT_CLOSED_KEEP). NO neighbour is
integrated, NO draw of the neighbour sampler is made, NO candidate radius of any kind is computed
or stored. Candidates that are not built get a row with their state and nothing else.

Fields of a row that say where the candidate stands:
    state                 the state in the list file, by the GENERATED closure error:
                          "closed" | "not_closed" | "not_built" (the list files are unchanged)
    closure_state         "closed_as_generated" | "closed_by_preparation" |
                          "not_closed_after_preparation" | "not_built"
    closed_by_preparation true when the generated closure error is above the bound and the
                          frozen preparation's own refinement brought it to the bound or below
    group                 in_scope | short_horizon | stable_out_of_scope | unstable | undecided |
                          prep_failed (records that are used); not_closed; not_built

Run from the campaign folder, with PYTHONDONTWRITEBYTECODE=1 exported:
    .env/bin/python -B experiments/131_round4_families/label_lists.py <set> <test|pilot> --workers 5
Writes results/131_round4_families/labels/<set>_<kind>_labels.jsonl (one row per candidate, in
draw order; no time stamp and no CPU time, so that a second run gives the same bytes) and
logs/label_<set>_<kind>.json (CPU times). Option --reuse keeps the rows of the stored file whose
record is unchanged (after a list was lengthened).
"""
from __future__ import annotations

import argparse
import collections
import json
import time

import r4f_lib as F
import r4f_lists as L

CLOSURE_STATES = ("closed_as_generated", "closed_by_preparation", "not_closed_after_preparation", "not_built")
#: closure states of the candidates whose record is used (served to later stages, labelled)
USED = ("closed_as_generated", "closed_by_preparation")


def labels_path(key, kind):
    return F.LABELS / ("%s_%s_labels.jsonl" % (key, kind))


def label_one(item):
    """The row of one built record by the blind chain. A record that does not meet the closure
    bound after the frozen preparation loses every label inside this worker."""
    rec = item["rec"]
    row, cpu = F.blind_row(rec)
    sha = F.sha256_text(F.dump_compact(rec))
    if row.get("status") == "ok" and row.get("meets_closure_bound") is not True:
        row = {k: row[k] for k in F.NOT_CLOSED_KEEP if k in row}
        row["record_sha256"] = sha
        row["group"] = "not_closed"
        return F.plain(row), cpu
    row["record_sha256"] = sha
    if item["set"] == "N2":
        import n2_hierarchy as H
        row["hierarchy"] = H.hierarchy(rec)
    row["group"] = F.group_of(row)
    return F.plain(row), cpu


def closure_state(list_state, row):
    """The closure state of a candidate from its state in the list file and its row of the blind
    chain. A record whose preparation failed keeps the closure state of its generated closure."""
    if list_state == "not_built":
        return "not_built"
    if list_state == "closed":
        if row.get("status") == "ok" and row.get("meets_closure_bound") is not True:
            raise RuntimeError("%s: closed as generated, not closed in the frozen preparation" % row["id"])
        return "closed_as_generated"
    if row.get("status") == "ok" and row.get("meets_closure_bound") is True:
        return "closed_by_preparation"
    return "not_closed_after_preparation"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("set", choices=L.SETS)
    ap.add_argument("kind", choices=("test", "pilot"))
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--reuse", action="store_true")
    a = ap.parse_args()
    print(F.BANNER, flush=True)
    snap = L.load(a.set, a.kind)
    recs = {r["id"]: r for r in snap["records"] + snap["not_closed"]}
    order = [recs[c["id"]] for c in snap["candidates"] if c["state"] != "not_built"]
    old = {r["id"]: r for r in F.read_jsonl(labels_path(a.set, a.kind))} if a.reuse else {}
    todo = [r for r in order
            if not (r["id"] in old and old[r["id"]].get("record_sha256") == F.sha256_text(F.dump_compact(r))
                    and "closure_state" in old[r["id"]])]
    t0 = time.time()
    res = F.run_pool(label_one, [{"set": a.set, "rec": r} for r in todo], a.workers, progress=50)
    new = {row["id"]: row for row, _ in res}
    cpu = [c.get("cpu_blind", 0.0) for _, c in res]
    rows = []
    for c in snap["candidates"]:
        base = {"id": c["id"], "state": c["state"], "list_index": c["index"]}
        if "pilot_kind" in c:
            base["pilot_kind"] = c["pilot_kind"]
        if c["state"] == "not_built":
            rows.append(dict(base, group="not_built", closure_state="not_built", closed_by_preparation=False))
            continue
        if c["id"] not in recs:
            raise RuntimeError("no record for " + c["id"])
        row = new[c["id"]] if c["id"] in new else old[c["id"]]
        cs = closure_state(c["state"], row)
        if (cs in USED) != (row["group"] != "not_closed"):
            raise RuntimeError("group and closure state of %s disagree" % c["id"])
        rows.append(dict(row, **base, closure_state=cs, closed_by_preparation=(cs == "closed_by_preparation")))
    text = "".join(json.dumps(F.plain(r), sort_keys=True) + "\n" for r in rows)
    F.write_text(labels_path(a.set, a.kind), text)
    groups = collections.Counter(r["group"] for r in rows)
    states = collections.Counter(r["closure_state"] for r in rows)
    log = {"set": a.set, "list": a.kind, "n_candidates": len(rows), "labelled_now": len(res),
           "reused": len(order) - len(res), "groups": dict(groups), "closure_states": dict(states), "workers": a.workers,
           "cpu_blind_seconds_total": float(sum(cpu)), "cpu_blind_seconds_max": float(max(cpu)) if cpu else None,
           "cpu_blind_seconds_median": float(sorted(cpu)[len(cpu) // 2]) if cpu else None,
           "wall_seconds": time.time() - t0, "sha256": F.sha256_text(text),
           "list_file_sha256": F.sha256_file(L.list_path(a.set, a.kind))}
    F.write_json(F.LOGS / ("label_%s_%s.json" % (a.set, a.kind)), log)
    print("%s %s: %d candidates, closure states %s, groups %s; cpu %.0f s, wall %.0f s" % (
        a.set, a.kind, len(rows), dict(states), dict(groups), log["cpu_blind_seconds_total"], log["wall_seconds"]))


if __name__ == "__main__":
    main()
