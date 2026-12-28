"""Round 4: the second code against the library, orbit by orbit (agent label compare-1, 27 December 2026).

Reads four tables and computes nothing on an orbit:
  results/136_round4_second_code/second/dev_second.csv, standin_second.csv   (second code; checksums checked first)
  results/136_round4_second_code/compare/lib_dev.csv, lib_standin.csv         (library, fresh run by lib_run.py)
and, to see that the fresh run equals the stored tables of the library,
  results/132_round4_rule/dev_per_orbit.csv, standin_per_orbit.csv.

Writes, in results/136_round4_second_code/compare/:
  per_orbit_round1.csv    one row per orbit: both values and the relative difference of every quantity, flags
  summary_round1.json     distributions per set, counts beyond the defaults, disagreements, T_text, T_own

Relative difference: |second code / library - 1| (for "library seed 2 against library seed 1":
|seed 2 / seed 1 - 1|). Percentiles: numpy.percentile, linear interpolation.

Development orbits of rounds 1 to 3 and the Lagrange stand-ins only.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SEC = ROOT / "results" / "136_round4_second_code" / "second"
OUT = ROOT / "results" / "136_round4_second_code" / "compare"
INP = ROOT / "results" / "136_round4_second_code" / "inputs"
LIBRES = ROOT / "results" / "132_round4_rule"
LIBPY = ROOT / "experiments" / "132_round4_rule" / "r4_rule.py"

DEFAULT_TEXT = 1e-4
DEFAULT_OWN = 1e-2

SETS = ["A", "D", "C2", "L", "H", "U", "devA", "devD", "devC2", "devC2p", "devR2b", "devL", "devH"]

# quantity -> (library seed-1 column, library seed-2 column or None, stem of the second code)
CLOUD_Q = [
    ("P_R", "P_R", "P_R_cloud2", "P_R"),
    ("P_V", "P_V", "P_V_cloud2", "P_V"),
    ("rho_geo", "rho_geo", "rho_geo_cloud2", "rho_geo"),
    ("rho_res", "rho_res", "rho_res_cloud2", "rho_res"),
    ("E_perp", "E_perp", "E_perp_cloud2", "E_perp"),
    ("cap", "cap", None, "cap"),                       # library seed 2: 1.41 / E_perp_cloud2 formed here
]
# further numbers of the seed-1 cloud and of no cloud: (name, library column, second-code column)
OTHER_Q = [
    ("rho_S2", "rho_S2", "rho_S2"),
    ("kappa_1", "kappa_1", "kappa_1"),
    ("kappa_2", "kappa_2", "kappa_2"),
    ("kappa_exact", "kappa_exact", "kappa_exact"),
    ("P_R_share_045", "P_R_share_045", "P_R_045_s1"),
    ("P_R_share_055", "P_R_share_055", "P_R_055_s1"),
    ("P_V_share_045", "P_V_share_045", "P_V_045_s1"),
    ("P_V_share_055", "P_V_share_055", "P_V_055_s1"),
    ("E_perp_share_045", "E_perp_share_045", "E_perp_045_s1"),
    ("E_perp_share_055", "E_perp_share_055", "E_perp_055_s1"),
    ("conditioning_factor_R", "conditioning_factor_R", "ratio_R_s1"),
    ("conditioning_factor_V", "conditioning_factor_V", "ratio_V_s1"),
    ("carrier_R_weight", "carrier_R_weight", "carrier_share_R_s1"),
    ("carrier_V_weight", "carrier_V_weight", "carrier_share_V_s1"),
    ("weight_reaching_a_line_R", "weight_reaching_a_line_R", "posweight_R_s1"),
    ("weight_reaching_a_line_V", "weight_reaching_a_line_V", "posweight_V_s1"),
    ("rank_ratio_min", "rank_ratio_min", "sv_ratio_min"),
]
# exact items: (name, library column, second-code column, map applied to the second code's cell)
CLASS_MAP = {"sign-definite": "definite", "single-mode": "single", "indefinite": "indefinite", "": ""}
EXACT = [
    ("status", "status", "status", None),
    ("K", "K", "K", None),
    ("m_1", "m_1", "m_1", None),
    ("m_2", "m_2", "m_2", None),
    ("flag cap R, seed 1", "cap_binds_R", "flag_cap_R_s1", None),
    ("flag cap V, seed 1", "cap_binds_V", "flag_cap_V_s1", None),
    ("flag cap R, seed 2", "cap_binds_R_cloud2", "flag_cap_R_s2", None),
    ("flag cap V, seed 2", "cap_binds_V_cloud2", "flag_cap_V_s2", None),
    ("flag ill-conditioned R", "ill_conditioned_R", "flag_ill_R_s1", None),
    ("flag ill-conditioned V", "ill_conditioned_V", "flag_ill_V_s1", None),
    ("flag sign-definite carrier", "definite_carrier_R", "flag_signdef_carrier_s1", None),
    ("rho_geo infinite (case 12)", "rho_geo_infinite", "flag_noline_R_s1", None),
    ("rho_res infinite (case 12)", "rho_res_infinite", "flag_noline_V_s1", None),
    ("carrier line R", "carrier_R", "carrier_R_s1", None),
    ("carrier class R", "carrier_R_class", "carrier_class_R_s1", CLASS_MAP),
    ("carrier line V", "carrier_V", "carrier_V_s1", None),
    ("carrier class V", "carrier_V_class", "carrier_class_V_s1", CLASS_MAP),
    ("number of lines, form R", "n_lines_R", "n_lines", None),
    ("number of sign-definite lines", "n_lines_definite", "n_lines_signdef", None),
    ("on a line (case 10)", "on_a_line", "n_on_line", None),
    ("Krein sign of the map, mode 1", "sigma_return_map_1", "krein_map_1", None),
    ("Krein sign of the map, mode 2", "sigma_return_map_2", "krein_map_2", None),
    ("turning points", "turning_points", "turning_points", None),
    ("more than 8 turning points (case 17)", "turning_points_reported_apart", "flag_turning_above_8", None),
    ("hull vertices (enters no radius)", "hull_vertices", "hull_vertices", None),
]
# flags of the second code's own-directions cloud against the library's registered cloud
OWN_EXACT = [
    ("flag cap R", "cap_binds_R", "flag_cap_R_own"),
    ("flag cap V", "cap_binds_V", "flag_cap_V_own"),
    ("flag ill-conditioned R", "ill_conditioned_R", "flag_ill_R_own"),
    ("flag ill-conditioned V", "ill_conditioned_V", "flag_ill_V_own"),
    ("flag sign-definite carrier", "definite_carrier_R", "flag_signdef_carrier_own"),
    ("carrier line R", "carrier_R", "carrier_R_own"),
    ("carrier line V", "carrier_V", "carrier_V_own"),
]


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def read(p):
    with open(p, newline="") as fh:
        return list(csv.DictReader(fh))


def num(s):
    if s is None or s == "" or s == "None":
        return math.nan
    return float(s)


def rel(a, b):
    """|a / b - 1|; 0 when both are the same infinity; nan when a value is missing."""
    if math.isnan(a) or math.isnan(b):
        return math.nan
    if a == b:
        return 0.0
    if math.isinf(a) or math.isinf(b) or b == 0:
        return math.inf
    return abs(a / b - 1.0)


def norm_exact(s):
    s = "" if s is None or s == "None" else str(s).strip()
    try:
        f = float(s)
        if f == int(f):
            return str(int(f))
    except ValueError:
        pass
    return s


def dist(vals, ids, default):
    v = np.asarray(vals, dtype=float)
    ok = np.isfinite(v)
    if not ok.any():
        return {"n": int(len(v)), "n_without_value": int((~ok).sum())}
    i = int(np.nanargmax(np.where(ok, v, -1)))
    return {"n": int(len(v)), "n_without_value": int((~ok).sum()), "median": float(np.median(v[ok])),
            "p99": float(np.percentile(v[ok], 99)), "max": float(v[i]), "argmax": ids[i],
            "beyond_default": int((v[ok] > default).sum()), "default": default,
            "beyond_ids": [ids[j] for j in np.flatnonzero(ok & (v > default))]}


def main():
    # ---- 1. the checksums that the second code stored before any comparison
    stored = {}
    for line in (SEC / "SHA256.txt").read_text().splitlines():
        h, name = line.split()
        stored[pathlib.Path(name).name] = h
    sums = {"dev_second.csv": sha(SEC / "dev_second.csv"), "standin_second.csv": sha(SEC / "standin_second.csv"),
            "dev_prep.jsonl": sha(INP / "dev_prep.jsonl"), "standin_prep.jsonl": sha(INP / "standin_prep.jsonl"),
            "r4second.py": sha(ROOT / "experiments" / "136_round4_second_code" / "code" / "r4second.py")}
    for k, v in sums.items():
        if stored[k] != v:
            raise SystemExit("checksum of %s differs from SHA256.txt of the second code: nothing compared" % k)
    summary = {"checksums_equal_to_second_code_SHA256_txt": sums, "library_r4_rule_py_sha256": sha(LIBPY),
               "lib_dev_csv_sha256": sha(OUT / "lib_dev.csv"), "lib_standin_csv_sha256": sha(OUT / "lib_standin.csv"),
               "relative_difference": "|second code / library - 1|", "percentile": "numpy.percentile, linear"}

    sec = read(SEC / "dev_second.csv") + read(SEC / "standin_second.csv")
    lib = read(OUT / "lib_dev.csv") + read(OUT / "lib_standin.csv")
    assert len(sec) == len(lib) == 879, (len(sec), len(lib))
    assert [r["id"] for r in sec] == [r["id"] for r in lib]
    cls = {}
    for line in (INP / "standin_prep.jsonl").read_text().splitlines():
        d = json.loads(line)
        cls[d["id"]] = d["class"]
    ids = [r["id"] for r in sec]
    for i in ids:   # blind rule: development orbits and stand-ins only
        assert i.split("#")[0] in SETS or i.startswith("r4standin-"), i
    group = [i.split("#")[0] if "#" in i else "standin-" + cls[i] for i in ids]
    summary["library_run_status"] = {s: sum(1 for r in lib if r["run_status"] == s) for s in sorted({r["run_status"] for r in lib})}
    summary["library_status"] = {s: sum(1 for r in lib if r["status"] == s) for s in sorted({r["status"] for r in lib})}
    summary["second_status"] = {s: sum(1 for r in sec if r["status"] == s) for s in sorted({r["status"] for r in sec})}
    summary["library_abstain_reasons"] = sorted({r["abstain_reason"] for r in lib if r["abstain_reason"]})
    summary["second_cases"] = sorted({r["case"] for r in sec if r["case"]} | {r["cloud_case_" + t] for r in sec for t in ("s1", "s2", "own") if r["cloud_case_" + t]})

    # ---- 2. the fresh library run against the stored tables of the library
    fresh_vs_stored = {}
    for name, fresh_file, stored_file, key in (("development", "lib_dev.csv", "dev_per_orbit.csv", "key"),
                                               ("stand-ins", "lib_standin.csv", "standin_per_orbit.csv", "id")):
        fr, st = read(OUT / fresh_file), read(LIBRES / stored_file)
        assert [r["id"] for r in fr] == [r[key] for r in st]
        cols = [c for c in fr[0] if c in st[0] and not c.startswith("cpu") and c not in ("id", "run_status", "library")]
        diff = []
        for a, b in zip(fr, st):
            for c in cols:
                x, y = a[c], b[c]
                try:
                    fx, fy = num(x), num(y)
                    same = (fx == fy) or (math.isnan(fx) and math.isnan(fy))
                except ValueError:
                    same = norm_exact(x) == norm_exact(y)
                if not same:
                    diff.append([a["id"], c, x, y])
        fresh_vs_stored[name] = {"orbits": len(fr), "columns_compared": len(cols), "columns": cols,
                                 "cells_compared": len(fr) * len(cols), "cells_that_differ": len(diff), "first_differences": diff[:20]}
    summary["fresh_library_run_against_stored_tables"] = fresh_vs_stored

    # ---- 3. per orbit
    rows = []
    for g, s, l in zip(group, sec, lib):
        r = {"id": s["id"], "group": g, "status_library": l["status"], "status_second": s["status"],
             "abstain_reason_library": l["abstain_reason"], "case_second": s["case"]}
        for q, c1, c2, stem in CLOUD_Q:
            l1 = num(l[c1])
            l2 = num(l[c2]) if c2 else 1.41 / num(l["E_perp_cloud2"])
            s1, s2, so = num(s[stem + "_s1"]), num(s[stem + "_s2"]), num(s[stem + "_own"])
            r.update({q + "_lib_s1": l1, q + "_sec_s1": s1, q + "_rel_s1": rel(s1, l1),
                      q + "_lib_s2": l2, q + "_sec_s2": s2, q + "_rel_s2": rel(s2, l2),
                      q + "_sec_own": so, q + "_rel_own": rel(so, l1), q + "_rel_own_symmetric": max(rel(so, l1), rel(l1, so)),
                      q + "_rel_lib_s2_s1": rel(l2, l1), q + "_rel_sec_s2_s1": rel(s2, s1),
                      q + "_rel_own_sec_s1": rel(so, s1)})
        for q, cl, cs in OTHER_Q:
            a, b = num(l[cl]), num(s[cs])
            r.update({q + "_lib": a, q + "_sec": b, q + "_rel": rel(b, a)})
        r["eig_miss_lib"], r["eig_miss_sec"] = num(l["eig_miss"]), num(s["eig_miss"])
        dis = []
        for name, cl, cs, mp_ in EXACT:
            a, b = norm_exact(l[cl]), norm_exact(s[cs])
            if mp_ is not None:
                b = mp_.get(b, b)
            if a != b:
                dis.append(name)
        r["exact_items_that_differ"] = "; ".join(dis)
        diso = []
        for name, cl, cs in OWN_EXACT:
            if norm_exact(l[cl]) != norm_exact(s[cs]):
                diso.append(name)
        r["own_cloud_flags_that_differ_from_library_seed_1"] = "; ".join(diso)
        for name, cl, cs, _ in EXACT[4:17]:
            r["lib: " + name], r["sec: " + name] = norm_exact(l[cl]), norm_exact(s[cs])
        r["hull_vertices_lib"], r["hull_vertices_sec"] = l["hull_vertices"], s["hull_vertices"]
        r["text_max_rel_forms_s1"] = max(r["P_R_rel_s1"], r["P_V_rel_s1"])
        r["text_max_rel_all_s1_s2"] = max(r[q + "_rel_" + t] for q, *_ in CLOUD_Q for t in ("s1", "s2"))
        r["own_max_rel_forms"] = max(r["P_R_rel_own"], r["P_V_rel_own"])
        r["beyond_default_text_1e-4"] = int(r["text_max_rel_all_s1_s2"] > DEFAULT_TEXT)
        r["beyond_default_own_1pct"] = int(r["own_max_rel_forms"] > DEFAULT_OWN)
        rows.append(r)

    with (OUT / "per_orbit_round1.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (repr(v) if isinstance(v, float) else v) for k, v in r.items()})

    # ---- 4. distributions
    groups = SETS + ["all 855 development", "standin-light", "standin-medium", "all 24 stand-ins", "all 879"]

    def members(gname):
        if gname == "all 855 development":
            return [i for i, g in enumerate(group) if not g.startswith("standin")]
        if gname == "all 24 stand-ins":
            return [i for i, g in enumerate(group) if g.startswith("standin")]
        if gname == "all 879":
            return list(range(len(group)))
        return [i for i, g in enumerate(group) if g == gname]

    comps = {"text_seed1": ("_rel_s1", DEFAULT_TEXT), "text_seed2": ("_rel_s2", DEFAULT_TEXT),
             "own_vs_library_seed1": ("_rel_own", DEFAULT_OWN), "library_seed2_vs_seed1": ("_rel_lib_s2_s1", DEFAULT_OWN),
             "second_seed2_vs_seed1": ("_rel_sec_s2_s1", DEFAULT_OWN), "own_vs_second_seed1": ("_rel_own_sec_s1", DEFAULT_OWN)}
    D = {}
    for cname, (suffix, default) in comps.items():
        D[cname] = {}
        for q, *_ in CLOUD_Q:
            D[cname][q] = {}
            for gname in groups:
                idx = members(gname)
                D[cname][q][gname] = dist([rows[i][q + suffix] for i in idx], [ids[i] for i in idx], default)
    D["no_cloud_and_other_seed1"] = {}
    for q, _, _ in OTHER_Q:
        D["no_cloud_and_other_seed1"][q] = {}
        for gname in ("all 855 development", "all 24 stand-ins"):
            idx = members(gname)
            D["no_cloud_and_other_seed1"][q][gname] = dist([rows[i][q + "_rel"] for i in idx], [ids[i] for i in idx], DEFAULT_TEXT)
    summary["distributions"] = D

    # ---- 5. exact items
    ex = {}
    for name, cl, cs, mp_ in EXACT:
        bad = []
        for s, l in zip(sec, lib):
            a, b = norm_exact(l[cl]), norm_exact(s[cs])
            if mp_ is not None:
                b = mp_.get(b, b)
            if a != b:
                bad.append([s["id"], a, b])
        ex[name] = {"orbits_that_differ": len(bad), "list_library_second": bad if len(bad) <= 40 else bad[:40]}
    summary["exact_items_library_against_second_seed1"] = ex
    exo = {}
    for name, cl, cs in OWN_EXACT:
        bad = [[s["id"], norm_exact(l[cl]), norm_exact(s[cs])] for s, l in zip(sec, lib) if norm_exact(l[cl]) != norm_exact(s[cs])]
        exo[name] = {"orbits_that_differ": len(bad), "list_library_second": bad[:40]}
    summary["flags_second_own_cloud_against_library_seed1"] = exo
    hv = [(int(l["hull_vertices"]), int(s["hull_vertices"])) for s, l in zip(sec, lib)]
    summary["hull_vertices"] = {"equal_on": sum(a == b for a, b in hv), "library_larger_on": sum(a > b for a, b in hv),
                                "second_larger_on": sum(a < b for a, b in hv)}
    summary["eig_miss_max"] = {"library": max(r["eig_miss_lib"] for r in rows), "second": max(r["eig_miss_sec"] for r in rows)}
    summary["flag_counts_library_development"] = {c: sum(1 for l in lib[:855] if norm_exact(l[c]) == "1") for c in
                                                  ("cap_binds_R", "cap_binds_V", "ill_conditioned_R", "ill_conditioned_V", "definite_carrier_R")}
    summary["flag_counts_library_standins"] = {c: sum(1 for l in lib[855:] if norm_exact(l[c]) == "1") for c in
                                               ("cap_binds_R", "cap_binds_V", "ill_conditioned_R", "ill_conditioned_V", "definite_carrier_R")}
    summary["ill_conditioned_ids_library"] = {c: [l["id"] for l in lib if norm_exact(l[c]) == "1"] for c in ("ill_conditioned_R", "ill_conditioned_V")}

    # ---- 6. the tolerances by the rule of the design (notes/19_round4_design.md, section 4.8)
    def largest(suffixes, quantities):
        best = (-1.0, None, None, None)
        for r in rows:
            for q in quantities:
                for sfx in suffixes:
                    v = r[q + sfx]
                    if math.isfinite(v) and v > best[0]:
                        best = (v, r["id"], q, sfx)
        return {"value": best[0], "orbit": best[1], "quantity": best[2], "comparison": best[3]}

    forms, allq = ["P_R", "P_V"], [q for q, *_ in CLOUD_Q]
    t = {"text_forms_seed1": largest(["_rel_s1"], forms), "text_forms_seed2": largest(["_rel_s2"], forms),
         "text_all_quantities_both_seeds": largest(["_rel_s1", "_rel_s2"], allq),
         "text_rho_S2": largest(["_rel"], ["rho_S2"]),
         "own_forms": largest(["_rel_own"], forms), "own_forms_symmetric": largest(["_rel_own_symmetric"], forms),
         "own_all_quantities": largest(["_rel_own"], allq)}
    t["T_text"] = max(DEFAULT_TEXT, t["text_all_quantities_both_seeds"]["value"], t["text_rho_S2"]["value"])
    t["T_own"] = max(DEFAULT_OWN, t["own_forms"]["value"])
    t["T_own_all_quantities"] = max(DEFAULT_OWN, t["own_all_quantities"]["value"])
    summary["tolerances"] = t
    summary["orbits_beyond_default_text"] = [r["id"] for r in rows if r["beyond_default_text_1e-4"]]
    summary["orbits_beyond_default_own"] = [[r["id"], r["P_R_rel_own"], r["P_V_rel_own"]] for r in rows if r["beyond_default_own_1pct"]]
    summary["orbits_own_above_half_percent"] = [[r["id"], r["P_R_rel_own"], r["P_V_rel_own"]] for r in rows if r["own_max_rel_forms"] > 0.005]

    (OUT / "summary_round1.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps({k: summary[k] for k in ("library_r4_rule_py_sha256", "library_run_status", "library_status", "second_status",
                                              "tolerances", "orbits_beyond_default_text", "orbits_beyond_default_own",
                                              "orbits_own_above_half_percent", "hull_vertices", "eig_miss_max")}, indent=1))
    print(json.dumps({k: v["orbits_that_differ"] for k, v in ex.items()}, indent=1))
    print(json.dumps({k: v["orbits_that_differ"] for k, v in exo.items()}, indent=1))
    print(json.dumps({k: {x: v[x] for x in ("orbits", "columns_compared", "cells_compared", "cells_that_differ", "first_differences")} for k, v in fresh_vs_stored.items()}, indent=1))


if __name__ == "__main__":
    main()
