"""Item 3, addition: the statement of LOGBOOK entry 21 on the re-check (protocol 5.5): "0 changes
between regular and not regular in 34,200 matched neighbours (each set 0)". Label v2 of protocol
5.2, written here, applied to every re-check record (tolerance 1e-15) and to the main record with
the same orbit, rung and k (tolerance 1e-18), at the horizon n_periods of the orbit. Read-only."""
import json
import math

from common import SETS, TEST, write_out


def regular_v2(rec, N):
    h = (rec.get("horizons") or {}).get(N)
    if not h or h.get("alive") is not True:
        return False
    en, mg = h.get("energy_err"), h.get("megno")
    if not (isinstance(en, (int, float)) and math.isfinite(en) and abs(en) <= 1e-9):
        return False
    if not (isinstance(mg, (int, float)) and math.isfinite(mg) and mg <= 3):
        return False
    return h["excursion"] <= 3 * rec["linear"][N]["excursion"]


out, total, changed = {}, 0, 0
for s in SETS:
    d = TEST / s
    sel = json.loads((d / "selection.json").read_text())
    nper = {e["id"]: str(e["n_periods"]) for e in sel["entries"] if e["selected"]}
    want, other = {}, {}
    with open(d / "recheck_tol.jsonl") as fh:
        for line in fh:
            r = json.loads(line)
            want[(r["orbit"], r["rho_index"], r["k"])] = regular_v2(r, nper[r["orbit"]])
            other[(r["orbit"], r["rho_index"], r["k"])] = (r["status"], r["steps"], r["phase"], r["norm"], (r["horizons"].get(nper[r["orbit"]]) or {}).get("megno"))
    n = main_only = re_only = same_status = same_steps = same_draw = same_megno = 0
    with open(d / "neighbours.jsonl") as fh:
        for line in fh:
            r = json.loads(line)
            key = (r["orbit"], r["rho_index"], r["k"])
            if key in want:
                n += 1
                a = regular_v2(r, nper[r["orbit"]])
                main_only += a and not want[key]
                re_only += want[key] and not a
                q = other[key]
                same_status += r["status"] == q[0]
                same_steps += r["steps"] == q[1]
                same_draw += (r["phase"], r["norm"]) == (q[2], q[3])
                mg = (r["horizons"].get(nper[r["orbit"]]) or {}).get("megno")
                same_megno += mg is not None and mg == q[4]
    tm = json.loads((d / "tables_meta.json").read_text())["recheck"]
    out[s] = {"matched": n, "recheck_records": len(want), "regular_in_main_run_only": main_only, "regular_in_recheck_only": re_only,
              "changes": main_only + re_only, "tables_meta_recheck": tm,
              "pairs_with_the_same_draw (phase and norm)": same_draw, "pairs_with_the_same_end_status": same_status,
              "pairs_with_the_same_step_count": same_steps, "pairs_with_an_identical_megno_at_n_periods": same_megno,
              "equal_to_tables_meta": (n, main_only + re_only, main_only, re_only) == (tm["neighbours_matched"], tm["changes_between_regular_and_not"],
                                                                                 tm["regular_in_main_run_only"], tm["regular_in_recheck_only"])}
    total += n
    changed += main_only + re_only
    print(s, out[s])
out["total_matched"] = total
out["total_changes"] = changed
write_out("s3b_recheck.json", json.dumps(out, indent=1) + "\n")
print("total matched", total, "changes", changed)
