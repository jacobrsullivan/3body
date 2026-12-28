"""Round 4, round 2 of the comparison (agent label compare-2, 27 December 2026): the library and
the second code (r4second 1.1) on altered copies of development rows.

No abstention occurs on the 855 development orbits and the 24 stand-ins, so the two tables say
nothing about the undefined cases of section 4.2 of the rule text. Both codes are handed the same
altered row:

  library      r4_rule.predict(row["orb"], row["twist"], row.get("K"), row.get("m"))      (seed 1 and seed 2)
  second code  r4second.predict(row)                                                      (seed 1, seed 2 and its own cloud)

Rows 0 to 43 are the 44 alterations of round 1 (taken from altered_inputs.py, unchanged; row 33 is
the one on which the codes differed in round 1). Rows 44 and after are new in round 2:
  - twist.status removed, null, the number 7, on devH#008; "failed" on D#000 (K = 3);
  - case 10 through the whole prediction: one stored angle of a development row moved onto a
    resonance line of step R4-7 exactly. The row is the development row for which the smallest
    move is needed, so that the eigenvalue miss of case 4 stays below 1e-4 where that is possible.
In round 1 the second code was called with two clouds and without its check on K; here it is
called as its command line calls it (three clouds, check on K).

The second part compares the list of lines of step R4-7 of both codes for made-up angles
(altered_inputs.lines_part of round 1, run again because the second code's file changed).

Both codes are imported read-only; neither file is edited. Development rows only. No neighbour is
integrated. The altered rows are made up: no number of this script is a prediction for an orbit.

    python -B altered_inputs_round2.py --workers 3
"""
from __future__ import annotations

import argparse
import copy
import csv
import json
import math
import multiprocessing as mp
import os
import pathlib
import sys
import time

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LIB = ROOT / "experiments" / "132_round4_rule"
CODE = ROOT / "experiments" / "136_round4_second_code" / "code"
OUT = ROOT / "results" / "136_round4_second_code" / "compare"
INP = ROOT / "results" / "136_round4_second_code" / "inputs" / "dev_prep.jsonl"
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

NUMBERS = [("P_R", "P_R_s1"), ("P_V", "P_V_s1"), ("rho_geo", "rho_geo_s1"), ("rho_res", "rho_res_s1"), ("E_perp", "E_perp_s1"),
           ("P_R_cloud2", "P_R_s2"), ("P_V_cloud2", "P_V_s2"), ("rho_geo_cloud2", "rho_geo_s2"), ("rho_res_cloud2", "rho_res_s2"),
           ("E_perp_cloud2", "E_perp_s2"), ("rho_S2", "rho_S2"), ("kappa_exact", "kappa_exact")]
FLAGS = [("cap_binds_R", "flag_cap_R_s1"), ("cap_binds_V", "flag_cap_V_s1"), ("cap_binds_R_cloud2", "flag_cap_R_s2"), ("cap_binds_V_cloud2", "flag_cap_V_s2"),
         ("ill_conditioned_R", "flag_ill_R_s1"), ("ill_conditioned_V", "flag_ill_V_s1"), ("definite_carrier_R", "flag_signdef_carrier_s1"),
         ("rho_geo_infinite", "flag_noline_R_s1"), ("rho_res_infinite", "flag_noline_V_s1"), ("n_lines_R", "n_lines"),
         ("n_lines_definite", "n_lines_signdef"), ("carrier_R", "carrier_R_s1"), ("carrier_V", "carrier_V_s1"), ("turning_points", "turning_points")]

K_VECTORS = [(0, 1), (0, 2), (0, 3), (0, 4)] + [(1, b) for b in range(-3, 4)] + [(2, b) for b in range(-2, 3)] + [(3, -1), (3, 0), (3, 1), (4, 0)]


def nearest_line(omega, K, m):
    """Step R4-7 of the text, written here: over the 20 vectors and the two admitted whole numbers of each,
    the smallest move of one stored angle that puts k . omega on the admitted whole number.
    Returns (move in turns, index of the angle, k, n)."""
    best = None
    for k1, k2 in K_VECTORS:
        y = k1 * omega[0] + k2 * omega[1]
        r = (-(k1 * m[0] + k2 * m[1])) % K
        n_low = r + K * math.floor((y - r) / K)
        for n in (n_low, n_low + K):
            d = n - y
            for j, kj in ((0, k1), (1, k2)):
                if kj != 0:
                    move = d / kj
                    if best is None or abs(move) < abs(best[0]):
                        best = (move, j, (k1, k2), n)
    return best


def on_the_line(omega, j, k, n):
    """The double nearest to the stored angle j for which k . omega equals n exactly in double precision (None if none is found)."""
    k1, k2 = k
    om = list(omega)
    kj = k[j]
    other = k[1 - j] * om[1 - j]
    x = (n - other) / kj
    cands = [x]
    lo = hi = x
    for _ in range(64):
        lo, hi = math.nextafter(lo, -math.inf), math.nextafter(hi, math.inf)
        cands += [lo, hi]
    for c in cands:
        om[j] = c
        if k1 * om[0] + k2 * om[1] == n:
            return c
    return None


def new_rows(lines):
    """The alterations that are new in round 2: (name, base id, case aimed at, spec)."""
    B, D = "devH#008", "D#000"
    new = [("twist.status removed", B, "section 2.1 (entry not read)", ("status_del",)),
           ("twist.status = null", B, "section 2.1 (entry not read)", ("status_set", None)),
           ("twist.status = 7 (a number)", B, "section 2.1 (entry not read)", ("status_set", 7)),
           ("twist.status = 'failed'", D, "section 2.1 (entry not read)", ("status_set", "failed"))]
    scan = []
    for rid, line in lines.items():
        row = json.loads(line)
        assert "#" in rid and not rid.startswith("r4")                      # development rows only
        mv = nearest_line(row["twist"]["omega"], int(row["K"]), [int(x) for x in row["m"]])
        scan.append((abs(mv[0]), rid, mv))
    scan.sort()
    picked = []
    for _a, rid, (move, j, k, n) in scan[:40]:
        row = json.loads(lines[rid])
        c = on_the_line(row["twist"]["omega"], j, k, n)
        if c is None:
            continue
        picked.append((rid, j, k, n, c, c - row["twist"]["omega"][j]))
        if len(picked) == 3:
            break
    for rid, j, k, n, c, shift in picked:
        new.append(("omega_%d moved by %.3g turns onto the line k = (%d, %d), n = %d" % (j + 1, shift, k[0], k[1], n), rid, "10",
                    ("omega_set", j, c)))
    info = {"smallest_moves_of_an_angle_onto_a_line (turns, id)": [[a, rid] for a, rid, _ in scan[:10]],
            "rows_picked (id, angle index, k, n, new angle, shift)": [[rid, j, list(k), n, c, s] for rid, j, k, n, c, s in picked]}
    return new, info


def apply_spec(row, spec):
    if spec[0] == "status_del":
        del row["twist"]["status"]
    elif spec[0] == "status_set":
        row["twist"]["status"] = spec[1]
    elif spec[0] == "omega_set":
        row["twist"]["omega"][spec[1]] = spec[2]
    else:
        raise ValueError(spec)


def work(job):
    n, name, base, aim, base_line, spec = job
    for p in (LIB, CODE, HERE):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    import r4_rule as R
    import r4second as S
    import altered_inputs as A1
    row = json.loads(base_line)
    assert row["id"] == base and "#" in base and not base.startswith("r4")       # development rows only
    row = copy.deepcopy(row)
    if spec is None:
        alt = A1.alterations()[n]
        assert alt[0] == name and alt[1] == base
        alt[3](row)
    else:
        apply_spec(row, spec)
    out = {"n": n, "alteration": name, "base_row": base, "case_aimed_at": aim, "new_in_round_2": int(spec is not None)}
    try:
        o = R.predict(row["orb"], row["twist"], row.get("K"), row.get("m"))
        out["lib_outcome"] = o["status"]
        out["lib_reason"] = o["abstain_reason"] or ""
        out["lib_case"] = A1.lib_case(o["abstain_reason"]) if o["status"] == "abstain" else ""
        for k, _ in NUMBERS + FLAGS:
            out["lib_" + k] = o[k]
        out["lib_eig_miss"] = o["eig_miss"]
        out["lib_sigma_equals_stored"] = o["sigma_equals_stored"]
    except Exception as exc:
        out["lib_outcome"] = "error raised"
        out["lib_reason"] = "%s: %s" % (type(exc).__name__, exc)
        out["lib_case"] = ""
    s = S.predict(row)                    # three clouds and the check on K, as the command line of the second code
    out["sec_outcome"], out["sec_case"], out["sec_note"] = s["status"], s["case"], s["note"]
    for k, ks in NUMBERS + FLAGS:
        out["sec_" + k] = s.get(ks)
    out["sec_eig_miss"] = s.get("eig_miss")
    out["sec_sigma_equals_stored"] = None if s.get("flag_krein_differs") is None else 1 - s["flag_krein_differs"]
    out["sec_P_R_own"], out["sec_P_V_own"] = s.get("P_R_own"), s.get("P_V_own")
    out["sec_version"] = S.VERSION
    # every column of the second code but the CPU columns, to set an altered row beside the unaltered one
    out["_sec_all"] = {k: v for k, v in s.items() if not k.startswith("cpu") and k not in ("id",)}
    return out


def isnum(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and not (isinstance(v, float) and math.isnan(v))


def judge(o):
    """(same outcome?, words). The same outcome: both give radii with numbers within 1e-4 and equal flags; or both
    abstain under the same case; or the library raises an error and the second code reports 'failed'."""
    lo, so = o["lib_outcome"], o["sec_outcome"]
    if lo == "radius" and so == "radius":
        worst, bad = 0.0, []
        for k, _ in NUMBERS:
            a, b = o.get("lib_" + k), o.get("sec_" + k)
            if isnum(a) != isnum(b):
                bad.append(k + " has a value in one code only")
            elif isnum(a) and a != b:
                if math.isinf(a) or math.isinf(b):
                    bad.append(k + " is infinite in one code only")
                else:
                    worst = max(worst, abs(b / a - 1.0))
        for k, _ in FLAGS + [("sigma_equals_stored", "")]:
            a, b = o.get("lib_" + k), o.get("sec_" + k)
            a, b = ("" if a is None else str(a)), ("" if b is None else str(b))
            if a != b:
                bad.append("%s: library %r, second code %r" % (k, a, b))
        o["largest_relative_difference"] = worst
        if bad or worst > 1e-4:
            return False, "both give radii; they differ: " + "; ".join(bad + (["numbers by %.3g" % worst] if worst > 1e-4 else []))
        return True, "both give radii, numbers to %.2g, flags equal" % worst
    if lo == "abstain" and so == "abstain":
        a, b = o.get("lib_rho_S2"), o.get("sec_rho_S2")
        if isnum(a) and isnum(b):
            extra = "; rho_S2 of both, relative difference %.2g" % (abs(b / a - 1.0) if a != b else 0.0)
        elif isnum(a) != isnum(b):
            extra = "; rho_S2 has a value in one code only"
        else:
            extra = "; rho_S2 in neither"
        if str(o["lib_case"]) == str(o["sec_case"]):
            return True, "both abstain, case %s%s" % (o["sec_case"], extra)
        return False, "both abstain, under different cases (library %s, second code %s)%s" % (o["lib_case"], o["sec_case"], extra)
    if lo == "error raised" and so == "failed":
        return True, "the library raises an error, the second code reports 'failed' (case %s)" % o["sec_case"]
    return False, "DIFFERENT OUTCOME: library %s, second code %s" % (lo, so)


def cells_that_differ(a, b):
    """Columns of the second code (CPU columns apart) in which two of its results differ."""
    bad = []
    for k in a:
        x, y = a[k], b.get(k)
        if x == y:
            continue
        if isinstance(x, float) and isinstance(y, float) and math.isnan(x) and math.isnan(y):
            continue
        bad.append(k)
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    if a.workers > 3:
        raise SystemExit("at most 3 workers beside the parent")
    import altered_inputs as A1
    lines = {json.loads(l)["id"]: l for l in INP.read_text().splitlines() if l.strip()}
    old = A1.alterations()
    assert len(old) == 44
    jobs = [(n, alt[0], alt[1], alt[2], lines[alt[1]], None) for n, alt in enumerate(old)]
    new, info = new_rows(lines)
    for name, base, aim, spec in new:
        jobs.append((len(jobs), name, base, aim, lines[base], spec))
    t0 = time.time()
    with mp.get_context("spawn").Pool(a.workers) as pool:
        rows = list(pool.imap(work, jobs, chunksize=1))
    unaltered = {r["base_row"]: r["_sec_all"] for r in rows if r["alteration"] == "unaltered"}
    for name, base, aim, spec in new:                # the unaltered row of a base that round 1 did not use
        if base not in unaltered:
            sys.path.insert(0, str(CODE))
            import r4second as S
            s = S.predict(json.loads(lines[base]))
            unaltered[base] = {k: v for k, v in s.items() if not k.startswith("cpu") and k != "id"}
    for r in rows:
        ok, words = judge(r)
        r["same_outcome"], r["judgement"] = int(ok), words
        allc = r.pop("_sec_all")
        if "twist.status" in r["alteration"]:
            bad = cells_that_differ(allc, unaltered[r["base_row"]])
            r["sec_columns_compared_with_the_unaltered_row"] = len(allc)
            r["sec_columns_that_differ_from_the_unaltered_row"] = len(bad)
            r["sec_columns_that_differ_names"] = "; ".join(bad)
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    front = ["n", "alteration", "base_row", "case_aimed_at", "new_in_round_2", "same_outcome", "judgement", "largest_relative_difference",
             "lib_outcome", "lib_case", "lib_reason", "sec_outcome", "sec_case", "sec_note"]
    keys = front + [k for k in keys if k not in front]
    with (OUT / "altered_inputs_round2.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (repr(v) if isinstance(v, float) else ("" if v is None else v)) for k, v in r.items()})
    lp = A1.lines_part()
    # round 1, for a side-by-side of the outcomes of the first 44 rows
    r1 = json.loads((OUT / "altered_inputs_round1.json").read_text())["rows"]
    changed = []
    for a_, b_ in zip(rows[:44], r1):
        assert a_["alteration"] == b_["alteration"] and a_["base_row"] == b_["base_row"]
        if (a_["lib_outcome"], str(a_["lib_case"]), a_["sec_outcome"], str(a_["sec_case"] or "")) != \
           (b_["lib_outcome"], str(b_["lib_case"]), b_["sec_outcome"], str(b_["sec_case"] or "")):
            changed.append({"n": a_["n"], "alteration": a_["alteration"],
                            "round 1 (library, case, second, case)": [b_["lib_outcome"], b_["lib_case"], b_["sec_outcome"], b_["sec_case"]],
                            "round 2": [a_["lib_outcome"], a_["lib_case"], a_["sec_outcome"], a_["sec_case"]]})
    out = {"rows": [{k: (None if isinstance(v, float) and not math.isfinite(v) else v) for k, v in r.items()} for r in rows],
           "rows_total": len(rows), "same_outcome": sum(r["same_outcome"] for r in rows),
           "same_outcome_first_44": sum(r["same_outcome"] for r in rows[:44]),
           "rows_whose_outcome_changed_since_round_1": changed, "case_10_scan": info, "lines_of_step_R4_7": lp,
           "second_code_version": sorted({r["sec_version"] for r in rows})}
    (OUT / "altered_inputs_round2.json").write_text(json.dumps(out, indent=1) + "\n")
    for r in rows:
        print("%2d %-9s %-70s | %s | %s" % (r["n"], r["base_row"], r["alteration"], "same" if r["same_outcome"] else "NOT THE SAME", r["judgement"]))
        if not r["same_outcome"]:
            print("      library: %s %s | second: %s %s %s" % (r["lib_outcome"], r["lib_reason"], r["sec_outcome"], r["sec_case"], r["sec_note"]))
        if "sec_columns_that_differ_from_the_unaltered_row" in r:
            print("      second code against its unaltered row: %d of %d columns differ %s" % (
                r["sec_columns_that_differ_from_the_unaltered_row"], r["sec_columns_compared_with_the_unaltered_row"], r["sec_columns_that_differ_names"]))
    print("outcome changed since round 1:", json.dumps(changed, indent=1))
    print("case 10 scan:", json.dumps(info, indent=1))
    print(json.dumps(lp, indent=1))
    print("same outcome on %d of %d rows; %.0f s wall" % (out["same_outcome"], len(rows), time.time() - t0))


if __name__ == "__main__":
    main()
