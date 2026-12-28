"""Round 4, comparison (agent label compare-1): the abstention cases of section 4.2 of the rule
text, on altered copies of two development rows, library against second code.

No abstention occurs on the 855 development orbits and the 24 stand-ins, so the two tables say
nothing about how the codes agree in the undefined cases. Here both codes are handed the same
altered row and their outcomes are set side by side:

  library      r4_rule.predict(row["orb"], row["twist"], row.get("K"), row.get("m"))   (both seeds)
  second code  r4second.predict(row, clouds = seed 1 and seed 2)

Base rows: devH#008 (orbit B of the text, K = 1, m = (0, 0)) and D#000 (K = 3, m = (2, 1)).
The second part compares the list of lines of step R4-7 of both codes for made-up angles and
every K from 1 to 7 (no orbit is involved).

Both codes are imported read-only; neither file is edited. Development orbits only. No neighbour
is integrated. The altered rows are made up: no number of this script is a prediction for an orbit.

    python -B altered_inputs.py --workers 3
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
import random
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

# reason of the library -> case number of section 4.2 of the text
REASON_CASE = [
    ("an input of the prediction is missing", 1), ("an input of the prediction has the wrong length", 1),
    ("a non-finite input", 1), ("a mass, the period or a scale is not positive", 1),
    ("a Krein sign", 2), ("a non-positive action unit", 2),
    ("K and m: no agreed value", 3), ("K or m is not a whole number", 3),
    ("the stored angles are not eigenvalue angles", 4), ("the conditions of the reduced normal space", 8),
    ("a ray without a direction", 9), ("the orbit sits on a resonance line", 10),
    ("the cap is not defined: no shape point", 15), ("the cap is not defined: E_perp", 16),
    ("a non-finite state or flow", 24),
]


def alterations():
    """(name, base id, case of the text that the alteration aims at, function on a copy of the row)."""
    def setk(path, value):
        def f(r):
            d = r
            for p in path[:-1]:
                d = d[p]
            d[path[-1]] = value
        return f

    def delk(path):
        def f(r):
            d = r
            for p in path[:-1]:
                d = d[p]
            del d[path[-1]]
        return f

    def many(*fs):
        def f(r):
            for g in fs:
                g(r)
        return f

    B, D = "devH#008", "D#000"
    A = [
        ("unaltered", B, "none", lambda r: None),
        ("orb.ell missing", B, "1", delk(("orb", "ell"))),
        ("orb.relative_rotation missing", B, "1", delk(("orb", "relative_rotation"))),
        ("twist.tau missing", B, "1", delk(("twist", "tau"))),
        ("orb.period = NaN", B, "1", setk(("orb", "period"), math.nan)),
        ("orb.masses[0] = -1", B, "1", lambda r: r["orb"]["masses"].__setitem__(0, -1.0)),
        ("orb.u = 0", B, "1", setk(("orb", "u"), 0.0)),
        ("twist.omega[0] = +infinity", B, "1", lambda r: r["twist"]["omega"].__setitem__(0, math.inf)),
        ("orb.state0 with 11 entries", B, "1", lambda r: r["orb"]["state0"].pop()),
        ("twist.tau[0][1] = NaN", B, "1", lambda r: r["twist"]["tau"][0].__setitem__(1, math.nan)),
        ("orb.masses[1] given as a text that reads as its number", B, "1", lambda r: r["orb"]["masses"].__setitem__(1, repr(r["orb"]["masses"][1]))),
        ("orb.u given as the truth value true", B, "1", setk(("orb", "u"), True)),
        ("twist.sigma = [1, 0]", B, "2", setk(("twist", "sigma"), [1, 0])),
        ("twist.sigma = [2, 1]", B, "2", setk(("twist", "sigma"), [2, 1])),
        ("twist.sigma given as doubles", B, "none (whole values)", lambda r: r["twist"].__setitem__("sigma", [float(s) for s in r["twist"]["sigma"]])),
        ("twist.sigma given as texts", B, "2", lambda r: r["twist"].__setitem__("sigma", [str(s) for s in r["twist"]["sigma"]])),
        ("twist.action_unit = 0", B, "2", setk(("twist", "action_unit"), 0.0)),
        ("twist.action_unit negative", B, "2", lambda r: r["twist"].__setitem__("action_unit", -r["twist"]["action_unit"])),
        ("K = none, m = none", B, "3", many(setk(("K",), None), setk(("m",), None))),
        ("K = 0", B, "3", setk(("K",), 0)),
        ("K = 2.5", B, "3", setk(("K",), 2.5)),
        ("K = 1.0 and m = [0.0, 0.0] given as doubles", B, "none (whole values)", many(setk(("K",), 1.0), setk(("m",), [0.0, 0.0]))),
        ("K given as the text '1'", B, "3", setk(("K",), "1")),
        ("K given as the text 'one'", B, "3", setk(("K",), "one")),
        ("K given as the truth value true", B, "3", setk(("K",), True)),
        ("m = [0] (not a pair)", B, "3", setk(("m",), [0])),
        ("m = [0.5, 0]", B, "3", setk(("m",), [0.5, 0])),
        ("omega_1 raised by 0.001 turns", B, "4", lambda r: r["twist"]["omega"].__setitem__(0, r["twist"]["omega"][0] + 0.001)),
        ("omega_1 raised by 1e-6 turns", B, "none", lambda r: r["twist"]["omega"].__setitem__(0, r["twist"]["omega"][0] + 1e-6)),
        ("K = none and omega_1 raised by 0.001 turns", B, "3 and 4", many(setk(("K",), None), lambda r: r["twist"]["omega"].__setitem__(0, r["twist"]["omega"][0] + 0.001))),
        ("twist.tau = 0", B, "12, 19, 23", setk(("twist", "tau"), [[0.0, 0.0], [0.0, 0.0]])),
        ("stored sign sigma_1 reversed", B, "7", lambda r: r["twist"]["sigma"].__setitem__(0, -r["twist"]["sigma"][0])),
        ("omega_1 read as 1 - omega_1, sigma_1 reversed", B, "none (angle outside (0, 1/2))",
         many(lambda r: r["twist"]["omega"].__setitem__(0, 1.0 - r["twist"]["omega"][0]), lambda r: r["twist"]["sigma"].__setitem__(0, -r["twist"]["sigma"][0]))),
        ("twist.status = 'failed'", B, "section 2.2", setk(("twist", "status"), "failed")),
        ("bodies 1 and 2 at one place", B, "24", lambda r: r["orb"]["state0"].__setitem__(slice(2, 4), r["orb"]["state0"][0:2])),
        ("unaltered", D, "none", lambda r: None),
        ("K = 1, m = (0, 0)", D, "none (made-up K, m)", many(setk(("K",), 1), setk(("m",), [0, 0]))),
        ("K = 2, m = (1, 0)", D, "none (made-up K, m)", many(setk(("K",), 2), setk(("m",), [1, 0]))),
        ("K = 4, m = (1, 3)", D, "none (made-up K, m)", many(setk(("K",), 4), setk(("m",), [1, 3]))),
        ("K = 5, m = (2, 4)", D, "none (made-up K, m)", many(setk(("K",), 5), setk(("m",), [2, 4]))),
        ("K = 6, m = (5, 1)", D, "none (made-up K, m)", many(setk(("K",), 6), setk(("m",), [5, 1]))),
        ("K = 7, m = (3, 5)", D, "none (made-up K, m)", many(setk(("K",), 7), setk(("m",), [3, 5]))),
        ("K = 3, m = (-1, -2) (the same residues as (2, 1))", D, "none", setk(("m",), [-1, -2])),
        ("K = 3.0, m = (2.0, 1.0) given as doubles", D, "none (whole values)", many(setk(("K",), 3.0), setk(("m",), [2.0, 1.0]))),
    ]
    return A


def lib_case(reason):
    for text, case in REASON_CASE:
        if reason.startswith(text):
            return case
    return None


def work(job):
    n, base_line = job
    for p in (LIB, CODE):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    import r4_rule as R
    import r4second as S
    name, base, aim, fn = alterations()[n]
    row = json.loads(base_line)
    assert row["id"] == base and "#" in base and not base.startswith("r4")     # development rows only
    row = copy.deepcopy(row)
    fn(row)
    out = {"n": n, "alteration": name, "base_row": base, "case_aimed_at": aim}
    try:
        o = R.predict(row["orb"], row["twist"], row.get("K"), row.get("m"))
        out["lib_outcome"] = o["status"]
        out["lib_reason"] = o["abstain_reason"]
        out["lib_case"] = lib_case(o["abstain_reason"]) if o["status"] == "abstain" else ""
        for k in ("P_R", "P_V", "rho_geo", "rho_res", "E_perp", "rho_S2", "kappa_exact", "P_R_cloud2", "P_V_cloud2", "cap_binds_R", "cap_binds_V",
                  "ill_conditioned_R", "ill_conditioned_V", "definite_carrier_R", "rho_geo_infinite", "rho_res_infinite", "sigma_equals_stored",
                  "n_lines_R", "n_lines_definite", "carrier_R", "carrier_V"):
            out["lib_" + k] = o[k]
    except Exception as exc:
        out["lib_outcome"] = "error raised"
        out["lib_reason"] = "%s: %s" % (type(exc).__name__, exc)
        out["lib_case"] = ""
    s = S.predict(row, clouds=S.CLOUDS[:2], with_k_check=False)
    out["sec_outcome"], out["sec_case"], out["sec_note"] = s["status"], s["case"], s["note"]
    for k, ks in (("P_R", "P_R_s1"), ("P_V", "P_V_s1"), ("rho_geo", "rho_geo_s1"), ("rho_res", "rho_res_s1"), ("E_perp", "E_perp_s1"),
                  ("rho_S2", "rho_S2"), ("kappa_exact", "kappa_exact"), ("P_R_cloud2", "P_R_s2"), ("P_V_cloud2", "P_V_s2"),
                  ("cap_binds_R", "flag_cap_R_s1"), ("cap_binds_V", "flag_cap_V_s1"), ("ill_conditioned_R", "flag_ill_R_s1"),
                  ("ill_conditioned_V", "flag_ill_V_s1"), ("definite_carrier_R", "flag_signdef_carrier_s1"),
                  ("rho_geo_infinite", "flag_noline_R_s1"), ("rho_res_infinite", "flag_noline_V_s1"), ("sigma_equals_stored", "flag_krein_differs"),
                  ("n_lines_R", "n_lines"), ("n_lines_definite", "n_lines_signdef"), ("carrier_R", "carrier_R_s1"), ("carrier_V", "carrier_V_s1")):
        out["sec_" + k] = s.get(ks)
    if out["sec_sigma_equals_stored"] is not None:
        out["sec_sigma_equals_stored"] = 1 - out["sec_sigma_equals_stored"]
    return out


def isnum(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and not (isinstance(v, float) and math.isnan(v))


def judge(o):
    """Do the two codes give the same outcome for this row?"""
    lo, so = o["lib_outcome"], o["sec_outcome"]
    if lo == "radius" and so == "radius":
        worst, bad = 0.0, []
        for k in ("P_R", "P_V", "rho_geo", "rho_res", "E_perp", "P_R_cloud2", "P_V_cloud2", "rho_S2"):
            a, b = o.get("lib_" + k), o.get("sec_" + k)
            if isnum(a) != isnum(b):
                bad.append(k + " has a value in one code only")
            elif isnum(a):
                if a == b:
                    continue
                if math.isinf(a) or math.isinf(b):
                    bad.append(k + " infinite in one code only")
                else:
                    worst = max(worst, abs(b / a - 1.0))
        for k in ("cap_binds_R", "cap_binds_V", "ill_conditioned_R", "ill_conditioned_V", "definite_carrier_R", "rho_geo_infinite", "rho_res_infinite",
                  "sigma_equals_stored", "n_lines_R", "n_lines_definite", "carrier_R", "carrier_V"):
            a, b = o.get("lib_" + k), o.get("sec_" + k)
            a = "" if a is None else str(a)
            b = "" if b is None else str(b)
            if a != b:
                bad.append("%s: library %r, second code %r" % (k, a, b))
        o["largest_relative_difference"] = worst
        if bad or worst > 1e-4:
            return "both give radii; they differ: " + "; ".join(bad + (["numbers by %.3g" % worst] if worst > 1e-4 else []))
        return "same: both give radii, numbers within 1e-4, flags equal"
    if lo == "abstain" and so == "abstain":
        extra = ""
        a, b = o.get("lib_rho_S2"), o.get("sec_rho_S2")
        if isnum(a) and isnum(b):
            extra = "; rho_S2 of both, relative difference %.2g" % (abs(b / a - 1.0) if a != b else 0.0)
        elif isnum(a) != isnum(b):
            extra = "; rho_S2 has a value in one code only"
        if str(o["lib_case"]) == str(o["sec_case"]):
            return "same: both abstain, case %s%s" % (o["sec_case"], extra)
        return "both abstain, under different cases (library %s, second code %s)%s" % (o["lib_case"], o["sec_case"], extra)
    if lo == "error raised" and so == "failed":
        return "same: the library raises an error, the second code reports 'failed' (case %s)" % o["sec_case"]
    return "DIFFERENT OUTCOME: library %s, second code %s" % (lo, so)


def lines_part():
    """Step R4-7: the list of lines of both codes for made-up angles, K = 1..7, any m."""
    for p in (LIB, CODE):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    import r4_rule as R
    import r4second as S
    rng = random.Random(136001)
    trials = []
    for _ in range(4000):
        K = rng.randint(1, 7)
        trials.append(([rng.uniform(0.0, 0.5), rng.uniform(0.0, 0.5)], K, (rng.randint(-9, 9), rng.randint(-9, 9))))
    for om in ([0.25, 0.3], [0.125, 0.375], [0.5, 0.25], [0.2, 0.4], [1.0 / 3.0, 0.1], [0.3, 0.3], [0.1, 0.45], [0.75, 0.125], [0.0, 0.3]):
        for K in range(1, 8):
            for m in ((0, 0), (1, 0), (2, 1), (-1, 3), (5, 4)):
                trials.append((om, K, m))
    sig = (1, -1)
    res = {"trials": len(trials), "lists_equal": 0, "lists_differ": 0, "on_a_line_equal": 0, "on_a_line_differ": 0,
           "trials_on_a_line_library": 0, "classes_equal": 0, "classes_differ": 0, "first_differences": []}
    cmap = {"sign-definite": "definite", "single-mode": "single", "indefinite": "indefinite"}
    for om, K, m in trials:
        la = [(a, b, n, d) for a, b, n, d, _o in R.primitive_lines(om, K, m)]
        on_a = bool(R.sits_on_a_line(om, K, m))
        lb_full, on_b = S.resonance_lines(om, K, m, sig)
        lb = [(l["k1"], l["k2"], l["n"], l["d"]) for l in lb_full]
        same = la == lb
        res["lists_equal" if same else "lists_differ"] += 1
        res["on_a_line_equal" if on_a == bool(on_b) else "on_a_line_differ"] += 1
        res["trials_on_a_line_library"] += int(on_a)
        ca = [R.line_class(a, b, sig) for a, b, n, d in la]
        cb = [cmap[l["cls"]] for l in lb_full]
        res["classes_equal" if ca == cb else "classes_differ"] += 1
        if (not same or on_a != bool(on_b) or ca != cb) and len(res["first_differences"]) < 5:
            res["first_differences"].append({"omega": om, "K": K, "m": list(m), "library": la, "second": lb, "on_a_line": [on_a, on_b]})
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    if a.workers > 3:
        raise SystemExit("at most 3 workers beside the parent")
    lines = {json.loads(l)["id"]: l for l in INP.read_text().splitlines() if l.strip()}
    alts = alterations()
    jobs = [(n, lines[alts[n][1]]) for n in range(len(alts))]
    t0 = time.time()
    with mp.get_context("spawn").Pool(a.workers) as pool:
        rows = list(pool.imap(work, jobs, chunksize=1))
    keys = []
    for r in rows:
        r["judgement"] = judge(r)
        for k in r:
            if k not in keys:
                keys.append(k)
    front = ["n", "alteration", "base_row", "case_aimed_at", "judgement", "largest_relative_difference", "lib_outcome", "lib_case", "lib_reason",
             "sec_outcome", "sec_case", "sec_note"]
    keys = front + [k for k in keys if k not in front]
    with (OUT / "altered_inputs_round1.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (repr(v) if isinstance(v, float) else ("" if v is None else v)) for k, v in r.items()})
    lp = lines_part()
    (OUT / "altered_inputs_round1.json").write_text(json.dumps({"rows": [{k: (None if isinstance(v, float) and not math.isfinite(v) else v) for k, v in r.items()} for r in rows],
                                                                "lines_of_step_R4_7": lp}, indent=1) + "\n")
    for r in rows:
        print("%2d %-9s %-55s | %s" % (r["n"], r["base_row"], r["alteration"], r["judgement"]))
        if not r["judgement"].startswith("same"):
            print("      library: %s %s | second: %s %s %s" % (r["lib_outcome"], r["lib_reason"], r["sec_outcome"], r["sec_case"], r["sec_note"]))
    print(json.dumps(lp, indent=1))
    print("%.0f s wall" % (time.time() - t0))


if __name__ == "__main__":
    main()
