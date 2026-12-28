"""Round 4, round 3 of the comparison: the second code brought to the amended text (r4second 1.2)
against the library after rule amendment 1 (r4_rule 1.1), orbit by orbit (agent label compare-3,
27 December 2026).

It reads tables and computes nothing on an orbit:

  results/136_round4_second_code/second/dev_second.csv, standin_second.csv                 second code 1.2
  results/136_round4_second_code/second/dev_second_round2.csv, standin_second_round2.csv   second code 1.1 (round 2)
  results/136_round4_second_code/compare/lib_dev_round3.csv, lib_standin_round3.csv        library 1.1, fresh run of round 3
  results/136_round4_second_code/compare/lib_dev_round2.csv, lib_standin_round2.csv        library 1.0, fresh run of round 2
  results/132_round4_rule/dev_per_orbit.csv, standin_per_orbit.csv                         library, stored tables
  results/136_round4_second_code/compare/per_orbit_round2.csv                              round 2, for a cross-check

Order of the work: (1) the checksums that the second code stored (second/SHA256.txt) are compared
with the files, and nothing else is read if one differs; (2) the tables are set side by side.

Writes, in results/136_round4_second_code/compare/:
  per_orbit_round3.csv     one row per orbit (855 development orbits, then 24 stand-ins)
  summary_round3.json      every distribution, count and list behind REPORT_round3.md

The difference of an orbit (the definition fixed for the tolerances): |P of the second code /
P of the library - 1|, the larger of the two forms, over the orbits on which both codes give a
radius; orbits on which only one code gives a radius are listed. Percentiles: numpy.percentile
with linear interpolation.

Development orbits of rounds 1 to 3 and the Lagrange stand-ins of experiment 132 only.

    python -B compare_round3.py
"""
from __future__ import annotations

import csv
import decimal
import hashlib
import json
import math
import pathlib
import sys

import numpy as np

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SEC = ROOT / "results" / "136_round4_second_code" / "second"
INP = ROOT / "results" / "136_round4_second_code" / "inputs"
OUT = ROOT / "results" / "136_round4_second_code" / "compare"
LIBRES = ROOT / "results" / "132_round4_rule"
LIBDIR = ROOT / "experiments" / "132_round4_rule"
CODE = ROOT / "experiments" / "136_round4_second_code" / "code"

D_TEXT = 1e-4      # default for a code that follows the text (LOGBOOK entry 27, decision 8)
D_OWN = 1e-2       # default for a code with its own directions

DEV_SETS = ["A", "D", "C2", "L", "H", "U", "devA", "devD", "devC2", "devC2p", "devR2b", "devL", "devH"]

# name, library column of the registered cloud, library column of the second cloud, stem of the second code
CLOUD = [("P_R", "P_R", "P_R_cloud2", "P_R"), ("P_V", "P_V", "P_V_cloud2", "P_V"),
         ("rho_geo", "rho_geo", "rho_geo_cloud2", "rho_geo"), ("rho_res", "rho_res", "rho_res_cloud2", "rho_res"),
         ("E_perp", "E_perp", "E_perp_cloud2", "E_perp"), ("cap", "cap", None, "cap")]
# numbers that use no cloud, or that the library gives for the registered cloud only
SINGLE = [("rho_S2", "rho_S2", "rho_S2"), ("kappa_exact", "kappa_exact", "kappa_exact"),
          ("kappa_1", "kappa_1", "kappa_1"), ("kappa_2", "kappa_2", "kappa_2"),
          ("P_R at share 0.45", "P_R_share_045", "P_R_045_s1"), ("P_R at share 0.55", "P_R_share_055", "P_R_055_s1"),
          ("P_V at share 0.45", "P_V_share_045", "P_V_045_s1"), ("P_V at share 0.55", "P_V_share_055", "P_V_055_s1"),
          ("E_perp at share 0.45", "E_perp_share_045", "E_perp_045_s1"), ("E_perp at share 0.55", "E_perp_share_055", "E_perp_055_s1"),
          ("conditioning factor R", "conditioning_factor_R", "ratio_R_s1"), ("conditioning factor V", "conditioning_factor_V", "ratio_V_s1"),
          ("weight share of the carrier R", "carrier_R_weight", "carrier_share_R_s1"),
          ("weight share of the carrier V", "carrier_V_weight", "carrier_share_V_s1"),
          ("weight reaching a line R", "weight_reaching_a_line_R", "posweight_R_s1"),
          ("weight reaching a line V", "weight_reaching_a_line_V", "posweight_V_s1")]
CLS = {"sign-definite": "definite", "single-mode": "single", "indefinite": "indefinite"}   # words of the second code -> words of the library
# items that must be equal: name, library column, function of the second code's row
ITEMS = [
    ("status", "status", lambda s: s["status"]),
    ("case of an abstention (empty: none)", "abstain_reason", lambda s: s["case"]),
    ("K", "K", lambda s: s["K"]),
    ("m_1", "m_1", lambda s: s["m_1"]),
    ("m_2", "m_2", lambda s: s["m_2"]),
    ("flag: the cap is the smaller radius, form R, seed 1", "cap_binds_R", lambda s: s["flag_cap_R_s1"]),
    ("flag: the cap is the smaller radius, form V, seed 1", "cap_binds_V", lambda s: s["flag_cap_V_s1"]),
    ("flag: the cap is the smaller radius, form R, seed 2", "cap_binds_R_cloud2", lambda s: s["flag_cap_R_s2"]),
    ("flag: the cap is the smaller radius, form V, seed 2", "cap_binds_V_cloud2", lambda s: s["flag_cap_V_s2"]),
    ("flag: ill-conditioned, form R", "ill_conditioned_R", lambda s: s["flag_ill_R_s1"]),
    ("flag: ill-conditioned, form V", "ill_conditioned_V", lambda s: s["flag_ill_V_s1"]),
    ("flag: a sign-definite line carries the level of rho_geo", "definite_carrier_R", lambda s: s["flag_signdef_carrier_s1"]),
    ("rho_geo is +infinity (case 12)", "rho_geo_infinite", lambda s: s["flag_noline_R_s1"]),
    ("rho_res is +infinity (case 12)", "rho_res_infinite", lambda s: s["flag_noline_V_s1"]),
    ("carrier of rho_geo: the line", "carrier_R", lambda s: s["carrier_R_s1"]),
    ("carrier of rho_geo: its class", "carrier_R_class", lambda s: CLS.get(s["carrier_class_R_s1"], s["carrier_class_R_s1"])),
    ("carrier of rho_res: the line", "carrier_V", lambda s: s["carrier_V_s1"]),
    ("carrier of rho_res: its class", "carrier_V_class", lambda s: CLS.get(s["carrier_class_V_s1"], s["carrier_class_V_s1"])),
    ("number of lines, form R", "n_lines_R", lambda s: s["n_lines"]),
    ("number of lines, form V", "n_lines_V", lambda s: str(int(s["n_lines"]) - int(s["n_lines_signdef"])) if s["n_lines"] != "" else ""),
    ("number of sign-definite lines", "n_lines_definite", lambda s: s["n_lines_signdef"]),
    ("the orbit sits on a line (case 10)", "on_a_line", lambda s: "" if s["n_on_line"] == "" else ("0" if s["n_on_line"] == "0" else "1")),
    ("Krein sign of the return map, mode 1", "sigma_return_map_1", lambda s: s["krein_map_1"]),
    ("Krein sign of the return map, mode 2", "sigma_return_map_2", lambda s: s["krein_map_2"]),
    ("the signs equal the stored ones (case 7)", "sigma_equals_stored", lambda s: "" if s["flag_krein_differs"] == "" else str(1 - int(s["flag_krein_differs"]))),
    ("count of turning points", "turning_points", lambda s: s["turning_points"]),
    ("more than 8 turning points (case 17)", "turning_points_reported_apart", lambda s: s["flag_turning_above_8"]),
    ("count of hull vertices (enters no radius)", "hull_vertices", lambda s: s["hull_vertices"]),
]
# the second code's own-directions cloud against the library's registered cloud (two clouds; not expected equal on every orbit)
OWN_ITEMS = [("flag: the cap is the smaller radius, form R", "cap_binds_R", "flag_cap_R_own"),
             ("flag: the cap is the smaller radius, form V", "cap_binds_V", "flag_cap_V_own"),
             ("flag: ill-conditioned, form R", "ill_conditioned_R", "flag_ill_R_own"),
             ("flag: ill-conditioned, form V", "ill_conditioned_V", "flag_ill_V_own"),
             ("flag: a sign-definite line carries the level of rho_geo", "definite_carrier_R", "flag_signdef_carrier_own"),
             ("carrier of rho_geo: the line", "carrier_R", "carrier_R_own"),
             ("carrier of rho_res: the line", "carrier_V", "carrier_V_own")]
# the 19 columns of step R4-12 that sentence A1.18 says are not formed for the second cloud
R412 = ["lambda_R_045", "lambda_R_055", "lambda_V_045", "lambda_V_055", "P_R_045", "P_R_055", "ratio_R", "flag_ill_R", "P_V_045", "P_V_055",
        "ratio_V", "flag_ill_V", "carrier_R", "carrier_class_R", "carrier_share_R", "flag_signdef_carrier", "carrier_V", "carrier_class_V", "carrier_share_V"]
# what the second code still writes for its second cloud beyond the seven values that A1.18 names for the library
S2_NAMED = ["rho_geo", "rho_res", "E_perp", "P_R", "P_V", "flag_cap_R", "flag_cap_V"]


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def table(p):
    with open(p, newline="") as fh:
        return list(csv.DictReader(fh))


def val(s):
    """A cell as a double; an empty cell or 'None' has no value (nan)."""
    if s is None:
        return math.nan
    s = s.strip()
    if s in ("", "None"):
        return math.nan
    return float(s)


def reldiff(a, b):
    """|a / b - 1|. nan when a value is missing; 0 when the two are the same number (also the same infinity)."""
    if math.isnan(a) or math.isnan(b):
        return math.nan
    if a == b:
        return 0.0
    if math.isinf(a) or math.isinf(b) or b == 0.0:
        return math.inf
    return abs(a / b - 1.0)


def whole(s):
    """Text of an exact item: '1.0' and '1' are the same; 'None' and '' are the same."""
    s = "" if s is None else str(s).strip()
    if s == "None":
        return ""
    try:
        f = float(s)
    except ValueError:
        return s
    if math.isfinite(f) and f == int(f):
        return str(int(f))
    return s


def same_cell(x, y):
    """Two cells of two tables written by different scripts: equal as doubles, or equal as text."""
    try:
        a, b = val(x), val(y)
        return a == b or (math.isnan(a) and math.isnan(b))
    except ValueError:
        return whole(x) == whole(y)


def is_double(x):
    try:
        val(x)
        return True
    except ValueError:
        return False


def distribution(values, ids, default):
    v = np.array(values, dtype=float)
    have = ~np.isnan(v)
    d = {"orbits": int(v.size), "without_a_value": int((~have).sum()), "default": default}
    if not have.any():
        return d
    w = v[have]
    wid = [i for i, h in zip(ids, have) if h]
    k = int(np.argmax(w))
    d.update({"median": float(np.median(w)), "p99": float(np.percentile(w, 99)), "largest": float(w[k]), "orbit_of_largest": wid[k],
              "beyond_default": int((w > default).sum()), "beyond_default_ids": [i for i, x in zip(wid, w) if x > default],
              "share_beyond_default": float((w > default).sum() / w.size)})
    return d


def round_up_to_next_hundredth_of_a_percent(x):
    """The smallest multiple of 0.0001 (0.01 %) that is at least x, from the decimal text of the double."""
    d = decimal.Decimal(repr(x))
    q = (d / decimal.Decimal("0.0001")).to_integral_value(rounding=decimal.ROUND_CEILING)
    return q * decimal.Decimal("0.0001")


def main():
    summary = {"written_by": "compare_round3.py (agent compare-3), round 3 of the comparison, 27 December 2026",
               "difference_of_an_orbit": "|P of the second code / P of the library - 1|, the larger of the two forms, over the orbits on which both codes give a radius",
               "relative_difference": "|a / b - 1|, the library (or the registered cloud) is b", "percentile": "numpy.percentile, linear interpolation"}

    # ------------------------------------------------------------------ 1. the stored checksums, before anything else
    stored = {}
    for line in (SEC / "SHA256.txt").read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            h, name = line.split()
            stored[name] = h
    where = {"dev_second.csv": SEC / "dev_second.csv", "standin_second.csv": SEC / "standin_second.csv",
             "dev_second_round2.csv": SEC / "dev_second_round2.csv", "standin_second_round2.csv": SEC / "standin_second_round2.csv",
             "dev_second_round1.csv": SEC / "dev_second_round1.csv", "standin_second_round1.csv": SEC / "standin_second_round1.csv",
             "../../../experiments/136_round4_second_code/code/r4second.py": CODE / "r4second.py",
             "../inputs/dev_prep.jsonl": INP / "dev_prep.jsonl", "../inputs/standin_prep.jsonl": INP / "standin_prep.jsonl"}
    chk = {}
    for name, h in stored.items():
        now = sha(where[name])
        chk[name] = {"stored": h, "file": now, "equal": h == now}
        if h != now:
            raise SystemExit("the checksum of %s is not the stored one: nothing is compared" % name)
    assert "dev_second.csv" in chk and "standin_second.csv" in chk
    summary["second_code_SHA256_txt"] = chk
    summary["second_code_WRITTEN_AT_txt"] = (SEC / "WRITTEN_AT.txt").read_text().strip()
    summary["sha256"] = {"library r4_rule.py (version 1.1)": sha(LIBDIR / "r4_rule.py"), "RULE_TEXT_ROUND4.md (amended)": sha(LIBDIR / "RULE_TEXT_ROUND4.md"),
                         "r4second.py (version 1.2)": sha(CODE / "r4second.py"),
                         "r4second_v1.1_round2.py.txt": sha(SEC / "r4second_v1.1_round2.py.txt"),
                         "dev_second.csv": sha(SEC / "dev_second.csv"), "standin_second.csv": sha(SEC / "standin_second.csv"),
                         "lib_dev_round3.csv": sha(OUT / "lib_dev_round3.csv"), "lib_standin_round3.csv": sha(OUT / "lib_standin_round3.csv"),
                         "lib_dev_round2.csv (round 2, library 1.0)": sha(OUT / "lib_dev_round2.csv"),
                         "lib_standin_round2.csv (round 2, library 1.0)": sha(OUT / "lib_standin_round2.csv"),
                         "dev_per_orbit.csv (stored)": sha(LIBRES / "dev_per_orbit.csv"), "standin_per_orbit.csv (stored)": sha(LIBRES / "standin_per_orbit.csv")}

    # ------------------------------------------------------------------ 2. the tables
    sec = table(SEC / "dev_second.csv") + table(SEC / "standin_second.csv")
    sec2 = table(SEC / "dev_second_round2.csv") + table(SEC / "standin_second_round2.csv")
    lib = table(OUT / "lib_dev_round3.csv") + table(OUT / "lib_standin_round3.csv")
    lib2 = table(OUT / "lib_dev_round2.csv") + table(OUT / "lib_standin_round2.csv")
    ids = [r["id"] for r in sec]
    assert len(ids) == 879 and len(set(ids)) == 879
    assert ids == [r["id"] for r in lib] == [r["id"] for r in sec2] == [r["id"] for r in lib2]
    cls = {}
    for line in (INP / "standin_prep.jsonl").read_text().splitlines():
        if line.strip():
            d = json.loads(line)
            cls[d["id"]] = d["class"]
    group = []
    for i in ids:                                  # blind rule: development sets of rounds 1 to 3 and the stand-ins, nothing else
        if "#" in i and i.split("#")[0] in DEV_SETS:
            group.append(i.split("#")[0])
        elif i.startswith("r4standin-") and i in cls:
            group.append("stand-ins, " + cls[i])
        else:
            raise SystemExit("an id that is neither a development orbit nor a stand-in: %s" % i)
    n_dev = sum(1 for g in group if g in DEV_SETS)
    assert n_dev == 855 and all(g in DEV_SETS for g in group[:855])
    inp_ids = [json.loads(l)["id"] for f in ("dev_prep.jsonl", "standin_prep.jsonl") for l in (INP / f).read_text().splitlines() if l.strip()]
    assert inp_ids == ids
    summary["orbits"] = {"development": n_dev, "stand-ins": 879 - n_dev, "per_group": {g: group.count(g) for g in dict.fromkeys(group)}}

    # 2a. second code: version 1.2 against version 1.1, every column but the CPU columns, as text
    cols = [c for c in sec[0] if not c.startswith("cpu")]
    assert list(sec[0]) == list(sec2[0])
    r412_s2 = [c + "_s2" for c in R412]
    assert all(c in cols for c in r412_s2)
    diff = [(a["id"], c, b[c], a[c]) for a, b in zip(sec, sec2) for c in cols if a[c] != b[c]]
    kinds = {"filled in 1.1, empty in 1.2, one of the 19 columns of step R4-12 for the second cloud": 0,
             "filled in 1.1, empty in 1.2, another column": 0, "empty in 1.1, filled in 1.2": 0, "filled in both and different": 0}
    for _i, c, old, new in diff:
        if old != "" and new == "":
            kinds["filled in 1.1, empty in 1.2, one of the 19 columns of step R4-12 for the second cloud" if c in r412_s2 else "filled in 1.1, empty in 1.2, another column"] += 1
        elif old == "" and new != "":
            kinds["empty in 1.1, filled in 1.2"] += 1
        else:
            kinds["filled in both and different"] += 1
    summary["second_code_1.2_against_1.1"] = {
        "columns": len(sec[0]), "cpu_columns_left_out": len(sec[0]) - len(cols), "columns_compared": len(cols),
        "cells_compared_development": 855 * len(cols), "cells_compared_standins": 24 * len(cols),
        "cells_that_differ": len(diff), "cells_that_differ_development": sum(1 for d in diff[:] if "#" in d[0]),
        "cells_that_differ_standins": sum(1 for d in diff if d[0].startswith("r4standin-")), "kinds": kinds,
        "columns_that_differ": sorted({d[1] for d in diff}),
        "R4-12 columns of the second cloud that hold a value in 1.2": sum(1 for s in sec for c in r412_s2 if s[c] != ""),
        "R4-12 columns of the second cloud that held a value in 1.1": sum(1 for s in sec2 for c in r412_s2 if s[c] != "")}
    s2_all = [c for c in sec[0] if c.endswith("_s2") and not c.startswith("cpu")]
    summary["second_cloud_columns_of_the_second_code_1.2"] = {
        "with a value on every row": [c for c in s2_all if all(s[c] != "" for s in sec)],
        "empty on every row": [c for c in s2_all if all(s[c] == "" for s in sec)],
        "the seven values that sentence A1.18 names": [c + "_s2" for c in S2_NAMED],
        "written beyond those seven": [c for c in s2_all if any(s[c] != "" for s in sec) and c[:-3] not in S2_NAMED]}

    # 2b. library 1.1: the fresh run of round 3 against the fresh run of round 2 (library 1.0), as text, and against the stored tables, as doubles
    lcols = [c for c in lib[0] if not c.startswith("cpu") and c != "library"]
    assert list(lib[0]) == list(lib2[0])
    ldiff = [(a["id"], c, b[c], a[c]) for a, b in zip(lib, lib2) for c in lcols if a[c] != b[c]]
    summary["library_round3_run_against_round2_run"] = {"columns": len(lib[0]), "columns_compared": len(lcols), "cells_compared": 879 * len(lcols),
                                                        "cells_compared_development": 855 * len(lcols), "cells_compared_standins": 24 * len(lcols),
                                                        "cells_that_differ": len(ldiff), "first": ldiff[:10],
                                                        "left_out": "the 5 CPU columns and the column library (the version text)"}
    fs = {}
    for name, rows_, stored_file, key in (("development", lib[:855], "dev_per_orbit.csv", "key"), ("stand-ins", lib[855:], "standin_per_orbit.csv", "id")):
        st = table(LIBRES / stored_file)
        assert [r["id"] for r in rows_] == [r[key] for r in st]
        cc = [c for c in rows_[0] if c in st[0] and not c.startswith("cpu") and c not in ("id", "run_status", "library")]
        bad = [(a["id"], c, b[c], a[c]) for a, b in zip(rows_, st) for c in cc if not same_cell(a[c], b[c])]
        as_double = sum(1 for a in rows_ for c in cc if is_double(a[c]))
        fs[name] = {"orbits": len(rows_), "columns_of_the_stored_table": len(st[0]), "columns_compared": len(cc), "cells_compared": len(rows_) * len(cc),
                    "cells_compared_as_doubles": as_double, "cells_compared_as_text": len(rows_) * len(cc) - as_double,
                    "cells_that_differ": len(bad), "first": bad[:10], "columns": cc}
    summary["library_round3_run_against_stored_tables"] = fs
    summary["library_run"] = {"run_status": {k: sum(1 for r in lib if r["run_status"] == k) for k in sorted({r["run_status"] for r in lib})},
                              "status": {k: sum(1 for r in lib if r["status"] == k) for k in sorted({r["status"] for r in lib})},
                              "abstain_reasons": sorted({r["abstain_reason"] for r in lib if r["abstain_reason"] not in ("", "None")}),
                              "version": sorted({r["library"] for r in lib}), "version_of_the_round_2_run": sorted({r["library"] for r in lib2}),
                              "cpu_total_median_development": float(np.median([val(r["cpu_total"]) for r in lib[:855]])),
                              "cpu_total_largest_development": float(max(val(r["cpu_total"]) for r in lib[:855])),
                              "cpu_total_median_standins": float(np.median([val(r["cpu_total"]) for r in lib[855:]]))}
    summary["second_code_run"] = {"status": {k: sum(1 for r in sec if r["status"] == k) for k in sorted({r["status"] for r in sec})},
                                  "case": sorted({r["case"] for r in sec if r["case"] != ""}),
                                  "cloud_case": sorted({r["cloud_case_" + t] for r in sec for t in ("s1", "s2", "own") if r["cloud_case_" + t] != ""}),
                                  "note": sorted({r["note"] for r in sec if r["note"] != ""})[:5]}

    # ------------------------------------------------------------------ 3. per orbit
    rows = []
    for g, s, l in zip(group, sec, lib):
        r = {"id": s["id"], "group": g, "library_status": l["status"], "library_abstain_reason": "" if l["abstain_reason"] == "None" else l["abstain_reason"],
             "library_run_status": l["run_status"], "second_status": s["status"], "second_case": s["case"],
             "second_cloud_case_s1": s["cloud_case_s1"], "second_cloud_case_s2": s["cloud_case_s2"], "second_cloud_case_own": s["cloud_case_own"]}
        lib_radius = l["status"] == "radius" and all(math.isfinite(val(l[c])) for c in ("P_R", "P_V"))
        sec_radius = s["status"] == "radius" and all(math.isfinite(val(s[c])) for c in ("P_R_s1", "P_V_s1"))
        r["library gives a radius"], r["second code gives a radius"] = int(lib_radius), int(sec_radius)
        r["radius in one code only"] = int(lib_radius != sec_radius)
        for q, c1, c2, stem in CLOUD:
            a1 = val(l[c1])
            a2 = val(l[c2]) if c2 else 1.41 / val(l["E_perp_cloud2"])     # the library stores no cap of its second cloud
            b1, b2, bo = val(s[stem + "_s1"]), val(s[stem + "_s2"]), val(s[stem + "_own"])
            r[q + " library seed 1"], r[q + " second seed 1"], r[q + " text seed 1"] = a1, b1, reldiff(b1, a1)
            r[q + " library seed 2"], r[q + " second seed 2"], r[q + " text seed 2"] = a2, b2, reldiff(b2, a2)
            r[q + " second own"], r[q + " own"], r[q + " own reversed"] = bo, reldiff(bo, a1), reldiff(a1, bo)
            r[q + " own signed"] = bo / a1 - 1.0 if math.isfinite(bo) and math.isfinite(a1) else math.nan
            r[q + " library seed 2 against 1"] = reldiff(a2, a1)
            r[q + " library seed 2 against 1 signed"] = a2 / a1 - 1.0 if math.isfinite(a2) and math.isfinite(a1) else math.nan
            r[q + " second seed 2 against 1"] = reldiff(b2, b1)
            r[q + " own against second seed 1"] = reldiff(bo, b1)
        for q, cl, cs in SINGLE:
            a, b = val(l[cl]), val(s[cs])
            r[q + " library"], r[q + " second"], r[q + " text"] = a, b, reldiff(b, a)
        r["eigenvalue miss library"], r["eigenvalue miss second"] = val(l["eig_miss"]), val(s["eig_miss"])
        r["smallest ratio of singular values library"], r["smallest ratio of singular values second"] = val(l["rank_ratio_min"]), val(s["sv_ratio_min"])
        bad = []
        for name, cl, f in ITEMS:
            a, b = whole(l[cl]), whole(f(s))
            r["library: " + name], r["second: " + name] = a, b
            if a != b:
                bad.append(name)
        r["items that differ (hull count apart)"] = "; ".join(x for x in bad if not x.startswith("count of hull"))
        r["hull count differs"] = int(any(x.startswith("count of hull") for x in bad))
        for k in ("flag_ill_R", "flag_ill_V", "flag_signdef_carrier", "carrier_R", "carrier_V"):
            r["second: %s_own" % k] = whole(s["%s_own" % k])
        r["own-cloud items that differ from the library's registered cloud"] = "; ".join(n for n, cl, cs in OWN_ITEMS if whole(l[cl]) != whole(s[cs]))
        text_all = [r[q + " text seed " + t] for q, *_ in CLOUD for t in ("1", "2")] + [r["rho_S2 text"]]
        # the difference of an orbit, by the definition fixed for the tolerances
        r["difference of the orbit, text's directions, seed 1 (registered forms)"] = max(r["P_R text seed 1"], r["P_V text seed 1"])
        r["difference of the orbit, text's directions, seed 2"] = max(r["P_R text seed 2"], r["P_V text seed 2"])
        r["difference of the orbit, text's directions, both seeds"] = max(r["P_R text seed 1"], r["P_V text seed 1"], r["P_R text seed 2"], r["P_V text seed 2"])
        r["difference of the orbit, own directions"] = max(r["P_R own"], r["P_V own"])
        r["largest text difference, every cloud quantity, both seeds, and rho_S2"] = max(text_all)
        r["largest own difference, every cloud quantity"] = max(r[q + " own"] for q, *_ in CLOUD)
        r["beyond 1e-4 (text's directions, forms, both seeds)"] = int(r["difference of the orbit, text's directions, both seeds"] > D_TEXT)
        r["beyond 1e-4 (text's directions, every cloud quantity and rho_S2)"] = int(r["largest text difference, every cloud quantity, both seeds, and rho_S2"] > D_TEXT)
        r["beyond 1 % (own directions, forms)"] = int(r["difference of the orbit, own directions"] > D_OWN)
        rows.append(r)
    one_only = [r["id"] for r in rows if r["radius in one code only"]]
    both = [i for i, r in enumerate(rows) if r["library gives a radius"] and r["second code gives a radius"]]
    summary["radius"] = {"both codes give a radius": len(both), "library only": [r["id"] for r in rows if r["library gives a radius"] and not r["second code gives a radius"]],
                         "second code only": [r["id"] for r in rows if r["second code gives a radius"] and not r["library gives a radius"]],
                         "neither": [r["id"] for r in rows if not r["second code gives a radius"] and not r["library gives a radius"]]}
    for i in both:
        r = rows[i]
        assert all(not (isinstance(v, float) and math.isnan(v)) for k, v in r.items() if k.endswith(("text seed 1", "text seed 2", " own"))), r["id"]

    with (OUT / "per_orbit_round3.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (repr(v) if isinstance(v, float) else v) for k, v in r.items()})

    # ------------------------------------------------------------------ 4. distributions per set
    groups = DEV_SETS + ["all 855 development", "stand-ins, light", "stand-ins, medium", "all 24 stand-ins", "all 879"]

    def idx(gname):
        if gname == "all 855 development":
            return list(range(855))
        if gname == "all 24 stand-ins":
            return list(range(855, 879))
        if gname == "all 879":
            return list(range(879))
        return [i for i, g in enumerate(group) if g == gname]

    comparisons = {"text, seed 1 against seed 1": (" text seed 1", D_TEXT), "text, seed 2 against seed 2": (" text seed 2", D_TEXT),
                   "own directions against library seed 1": (" own", D_OWN), "library seed 2 against library seed 1": (" library seed 2 against 1", D_OWN),
                   "second code seed 2 against its seed 1": (" second seed 2 against 1", D_OWN),
                   "own directions against the second code's seed 1": (" own against second seed 1", D_OWN)}
    dist = {}
    for cname, (sfx, default) in comparisons.items():
        dist[cname] = {q: {g: distribution([rows[i][q + sfx] for i in idx(g)], [ids[i] for i in idx(g)], default) for g in groups} for q, *_ in CLOUD}
    dist["no cloud, and further numbers of the registered cloud"] = {
        q: {g: distribution([rows[i][q + " text"] for i in idx(g)], [ids[i] for i in idx(g)], D_TEXT) for g in groups} for q, _, _ in SINGLE}
    for name, key, default in (("difference of the orbit, text's directions, seed 1", "difference of the orbit, text's directions, seed 1 (registered forms)", D_TEXT),
                               ("difference of the orbit, text's directions, seed 2", "difference of the orbit, text's directions, seed 2", D_TEXT),
                               ("difference of the orbit, text's directions, both seeds", "difference of the orbit, text's directions, both seeds", D_TEXT),
                               ("text, largest of every cloud quantity, both seeds, and rho_S2", "largest text difference, every cloud quantity, both seeds, and rho_S2", D_TEXT),
                               ("difference of the orbit, own directions", "difference of the orbit, own directions", D_OWN),
                               ("own, largest of every cloud quantity", "largest own difference, every cloud quantity", D_OWN)):
        dist[name] = {"per orbit": {g: distribution([rows[i][key] for i in idx(g)], [ids[i] for i in idx(g)], default) for g in groups}}
    summary["distributions"] = dist
    v = np.array([r["largest text difference, every cloud quantity, both seeds, and rho_S2"] for r in rows])
    summary["text_orbits_above_every_cloud_quantity"] = {"%g" % t: int((v > t).sum()) for t in (1e-12, 1e-10, 1e-9, 1e-8, 1e-7, 1e-6, 1e-5, 1e-4)}
    v = np.array([r["difference of the orbit, text's directions, both seeds"] for r in rows])
    summary["text_orbits_above_forms"] = {"%g" % t: int((v > t).sum()) for t in (1e-12, 1e-10, 1e-9, 1e-8, 1e-7, 1e-6, 1e-5, 1e-4)}
    v = np.array([r["difference of the orbit, own directions"] for r in rows])
    summary["own_orbits_above"] = {"%g" % t: int((v > t).sum()) for t in (0.001, 0.002, 0.003, 0.005, 0.0075, 0.01, 0.011, 0.0111)}
    summary["own_orbits_above_half_percent"] = sorted(([r["id"], r["P_R own"], r["P_V own"], r["library: flag: ill-conditioned, form R"],
                                                        r["library: flag: ill-conditioned, form V"]] for r in rows if r["difference of the orbit, own directions"] > 0.005),
                                                      key=lambda x: -max(x[1], x[2]))
    flagged = [i for i, r in enumerate(rows) if "1" in (r["library: flag: ill-conditioned, form R"], r["library: flag: ill-conditioned, form V"])]
    notflag = [i for i in range(879) if i not in flagged]
    summary["own_by_flag"] = {"orbits with an ill-conditioned flag": distribution([rows[i]["difference of the orbit, own directions"] for i in flagged], [ids[i] for i in flagged], D_OWN),
                              "orbits without": distribution([rows[i]["difference of the orbit, own directions"] for i in notflag], [ids[i] for i in notflag], D_OWN)}
    sg = {}
    for g in groups:
        ii = idx(g)
        sg[g] = {"own against library seed 1, P_R: mean": float(np.mean([rows[i]["P_R own signed"] for i in ii])),
                 "own against library seed 1, P_R: share negative": float(np.mean([rows[i]["P_R own signed"] < 0 for i in ii])),
                 "own against library seed 1, P_V: mean": float(np.mean([rows[i]["P_V own signed"] for i in ii])),
                 "library seed 2 against 1, P_R: mean": float(np.mean([rows[i]["P_R library seed 2 against 1 signed"] for i in ii])),
                 "library seed 2 against 1, P_R: share negative": float(np.mean([rows[i]["P_R library seed 2 against 1 signed"] < 0 for i in ii])),
                 "library seed 2 against 1, P_V: mean": float(np.mean([rows[i]["P_V library seed 2 against 1 signed"] for i in ii]))}
    summary["signed_means_per_set"] = sg

    # ------------------------------------------------------------------ 5. flags, counts, status, case
    items = {}
    for name, cl, f in ITEMS:
        bad = [[r["id"], r["library: " + name], r["second: " + name]] for r in rows if r["library: " + name] != r["second: " + name]]
        items[name] = {"orbits_that_differ": len(bad), "first (id, library, second)": bad[:12]}
    summary["items_library_against_second_registered_cloud"] = items
    own_items = {}
    for name, cl, cs in OWN_ITEMS:
        bad = [[s["id"], whole(l[cl]), whole(s[cs])] for s, l in zip(sec, lib) if whole(l[cl]) != whole(s[cs])]
        own_items[name] = {"orbits_that_differ": len(bad), "list (id, library seed 1, second own)": bad[:20]}
    summary["items_second_own_cloud_against_library_registered_cloud"] = own_items
    hv = [(int(l["hull_vertices"]), int(s["hull_vertices"])) for s, l in zip(sec, lib)]
    summary["hull_vertices"] = {"library_larger": sum(a > b for a, b in hv), "equal": sum(a == b for a, b in hv), "library_smaller": sum(a < b for a, b in hv)}
    fl = {}
    for name, col in (("the cap is the smaller radius, form R", "cap_binds_R"), ("the cap is the smaller radius, form V", "cap_binds_V"),
                      ("the cap is the smaller radius, form R, second cloud", "cap_binds_R_cloud2"), ("the cap is the smaller radius, form V, second cloud", "cap_binds_V_cloud2"),
                      ("ill-conditioned, form R", "ill_conditioned_R"), ("ill-conditioned, form V", "ill_conditioned_V"),
                      ("a sign-definite line carries the level of rho_geo", "definite_carrier_R")):
        fl[name] = {"development": sum(whole(l[col]) == "1" for l in lib[:855]), "stand-ins": sum(whole(l[col]) == "1" for l in lib[855:]),
                    "ids": [l["id"] for l in lib if whole(l[col]) == "1"] if col.startswith("ill") else None}
    summary["flag_counts_library"] = fl
    summary["flag_counts_second"] = {c: {"development": sum(whole(s[c]) == "1" for s in sec[:855]), "stand-ins": sum(whole(s[c]) == "1" for s in sec[855:]),
                                         "cells with a value": sum(s[c] != "" for s in sec)}
                                     for c in ("flag_cap_R_s1", "flag_cap_V_s1", "flag_ill_R_s1", "flag_ill_V_s1", "flag_signdef_carrier_s1",
                                               "flag_cap_R_s2", "flag_cap_V_s2", "flag_ill_R_s2", "flag_ill_V_s2", "flag_signdef_carrier_s2",
                                               "flag_cap_R_own", "flag_cap_V_own", "flag_ill_R_own", "flag_ill_V_own", "flag_signdef_carrier_own",
                                               "flag_krein_differs", "flag_turning_above_8", "flag_noline_R_s1", "flag_noline_V_s1")}
    summary["eigenvalue_miss_largest"] = {"library": max(r["eigenvalue miss library"] for r in rows), "second": max(r["eigenvalue miss second"] for r in rows)}
    summary["K_m_values"] = {k: sum(1 for l in lib if (whole(l["K"]), whole(l["m_1"]), whole(l["m_2"])) == k_) for k, k_ in
                             (("K=1, m=(0,0)", ("1", "0", "0")), ("K=3, m=(2,1)", ("3", "2", "1")))}
    summary["K_text_check_of_second_code_equals_K"] = sum(1 for s in sec if whole(s["K_text_check"]) == whole(s["K"]))
    summary["status_and_case"] = {"rows": 879,
                                  "status equal": sum(1 for r in rows if r["library_status"] == r["second_status"]),
                                  "library: abstain": sum(1 for r in rows if r["library_status"] == "abstain"),
                                  "library: error raised": sum(1 for r in rows if r["library_run_status"] != "ok"),
                                  "second: abstain": sum(1 for r in rows if r["second_status"] == "abstain"),
                                  "second: failed": sum(1 for r in rows if r["second_status"] == "failed"),
                                  "second: rows with a case": sum(1 for r in rows if r["second_case"] != ""),
                                  "library: rows with a reason of an abstention": sum(1 for r in rows if r["library_abstain_reason"] != "")}

    # ------------------------------------------------------------------ 6. the tolerances by the rule of LOGBOOK entry 27, decision 8
    def largest(keys, among=None):
        best = (-1.0, "", "")
        for i, r in enumerate(rows):
            if among is not None and i not in among:
                continue
            for k in keys:
                if math.isfinite(r[k]) and r[k] > best[0]:
                    best = (r[k], r["id"], k)
        return {"value": best[0], "orbit": best[1], "column": best[2]}

    both_set = set(both)
    forms = ["P_R", "P_V"]
    allq = [q for q, *_ in CLOUD]
    tol = {"text: forms, seed 1": largest([q + " text seed 1" for q in forms], both_set), "text: forms, seed 2": largest([q + " text seed 2" for q in forms], both_set),
           "text: forms, both seeds": largest([q + " text seed " + t for q in forms for t in ("1", "2")], both_set),
           "text: every cloud quantity, both seeds": largest([q + " text seed " + t for q in allq for t in ("1", "2")], both_set),
           "text: rho_S2": largest(["rho_S2 text"], both_set),
           "text: every number compared": largest([q + " text seed " + t for q in allq for t in ("1", "2")] + [q + " text" for q, _, _ in SINGLE], both_set),
           "own: forms": largest([q + " own" for q in forms], both_set), "own: forms, reversed ratio": largest([q + " own reversed" for q in forms], both_set),
           "own: every cloud quantity": largest([q + " own" for q in allq], both_set)}
    m_text = tol["text: forms, both seeds"]["value"]
    m_own = tol["own: forms"]["value"]
    tol["orbits on which both codes give a radius"] = len(both)
    tol["orbits on which only one code gives a radius"] = one_only
    tol["largest measured difference, text's directions"] = m_text
    tol["largest measured difference, own directions"] = m_own
    tol["T_text"] = max(D_TEXT, m_text)
    tol["T_text set by"] = "the default 1e-4" if m_text <= D_TEXT else "the largest measured difference (%s)" % tol["text: forms, both seeds"]["orbit"]
    up = round_up_to_next_hundredth_of_a_percent(m_own)
    tol["own: largest measured difference rounded up to the next 0.01 %"] = str(up)
    tol["T_own"] = float(max(up, decimal.Decimal("0.01")))
    tol["T_own as text"] = str(max(up, decimal.Decimal("0.01")))
    tol["T_own set by"] = "the default 1 %" if up <= decimal.Decimal("0.01") else "the largest measured difference (%s), rounded up" % tol["own: forms"]["orbit"]
    tol["margin of T_text over the largest form difference"] = D_TEXT / m_text
    tol["margin of T_text over the largest cloud quantity"] = D_TEXT / max(tol["text: every cloud quantity, both seeds"]["value"], tol["text: rho_S2"]["value"])
    tol["dex shift of evaluation 4 (1 + T_own)"] = math.log10(1.0 + tol["T_own"])
    tol["dex shift of evaluation 3 (1 - T_own)"] = -math.log10(1.0 - tol["T_own"])
    summary["tolerances"] = tol
    summary["orbits_beyond_default_text_forms"] = [r["id"] for r in rows if r["beyond 1e-4 (text's directions, forms, both seeds)"]]
    summary["orbits_beyond_default_text_every_cloud_quantity"] = [r["id"] for r in rows if r["beyond 1e-4 (text's directions, every cloud quantity and rho_S2)"]]
    summary["orbits_beyond_default_own"] = [[r["id"], r["P_R own"], r["P_V own"]] for r in rows if r["beyond 1 % (own directions, forms)"]]
    out_text = [r["id"] for r in rows if r["difference of the orbit, text's directions, both seeds"] > tol["T_text"]]
    out_own = [r["id"] for r in rows if r["difference of the orbit, own directions"] > tol["T_own"]]
    summary["orbits_beyond_stated_tolerances"] = {"T_text": out_text, "T_own": out_own}

    # ------------------------------------------------------------------ 7. cross-check with the per-orbit table of round 2 (another script, library 1.0, second code 1.1)
    r2 = table(OUT / "per_orbit_round2.csv")
    assert [r["id"] for r in r2] == ids
    sfx = (" library seed 1", " second seed 1", " text seed 1", " library seed 2", " second seed 2", " text seed 2", " second own", " own", " library seed 2 against 1")
    pairs = [q + s_ for q, *_ in CLOUD for s_ in sfx] + ["rho_S2 library", "rho_S2 second", "rho_S2 text", "kappa_exact library", "kappa_exact second", "kappa_exact text"]
    nd, worst, first = 0, 0.0, []
    for a, b in zip(rows, r2):
        for k in pairs:
            x, y = a[k], float(b[k])
            if x != y and not (math.isnan(x) and math.isnan(y)):
                nd += 1
                worst = max(worst, abs(x - y))
                if len(first) < 10:
                    first.append([a["id"], k, y, x])
    summary["cross_check_with_per_orbit_round2"] = {"columns": len(pairs), "cells_compared": 879 * len(pairs), "cells_that_differ": nd,
                                                    "largest_absolute_difference": worst, "first (id, column, round 2, round 3)": first}

    (OUT / "summary_round3.json").write_text(json.dumps(summary, indent=1) + "\n")
    for k in ("second_code_1.2_against_1.1", "second_cloud_columns_of_the_second_code_1.2", "library_round3_run_against_round2_run", "library_run",
              "second_code_run", "radius", "status_and_case", "tolerances", "orbits_beyond_default_text_forms", "orbits_beyond_default_text_every_cloud_quantity",
              "orbits_beyond_default_own", "orbits_beyond_stated_tolerances", "text_orbits_above_forms", "text_orbits_above_every_cloud_quantity", "own_orbits_above",
              "own_orbits_above_half_percent", "hull_vertices", "eigenvalue_miss_largest", "K_m_values", "cross_check_with_per_orbit_round2"):
        print(k, json.dumps(summary[k], indent=1))
    print("library against stored tables:", json.dumps({k: {a: b for a, b in v.items() if a != "columns"} for k, v in fs.items()}, indent=1))
    print("items that differ:", json.dumps({k: v["orbits_that_differ"] for k, v in items.items() if v["orbits_that_differ"]}))
    print("own-cloud items that differ:", json.dumps(own_items, indent=1))


if __name__ == "__main__":
    main()
