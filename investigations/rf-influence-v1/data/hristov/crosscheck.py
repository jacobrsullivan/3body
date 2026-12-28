#!/usr/bin/env python
"""Consistency checks of the Sofia (Hristov et al.) databases beyond the closure test.

Writes crosscheck.json next to this file.  Sections:

  files      redundant files really are redundant (numbered copies, region files, per-orbit
             files, PDF tables), and files of one sub-site line up row by row
  counts     stability classes and flags per subset, compared with what the papers state
  stability  the published multipliers are the same for the two starting states of one
             solution and for the same orbit in different sub-sites (row-alignment evidence);
             stability angles agree with the multipliers
  overlap    how many orbits (equal T* to 25 digits) and starting states (equal vx, vy)
             the subsets share, and whether their stability flags agree
  syzygy     syzygy sequences recomputed by integration and compared with the files
  monodromy  multipliers recomputed in double precision from variational equations
  twins      Euler and free-fall starting states of the 4,860 orbits are the same orbit:
             the Euler state reaches rest at T/4 in a triangle similar to the free-fall one
  near_equal_tstar   rows whose T* agree to many but not all digits: one solution or two?

Usage: python crosscheck.py [--skip-large] [--quick] [--sections stability,overlap,...]
"""
from __future__ import annotations

import argparse
import cmath
import json
import math
import os
import random
import re
import sys
import time
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import loader as L  # noqa: E402

# Seal (notes/11_completeness_review.md, finding 2b; data/SEALED_FILES.md). Until 25 December
# 2026 this script loaded every primary subset with the source's own loader and counted,
# compared and recomputed stability data of a lock-box subset as well. Now the subsets are
# loaded through rfi.catalog.load, which strips the stability fields of lock-box subsets, and
# every step that reads or recomputes stability data skips the names in LOCKBOX (tier "lockbox"
# in rfi.catalog.TIERS). The output of the run of 24 December lies in sealed/crosscheck.json.
sys.path.insert(0, os.path.join(HERE, "..", "..", "src"))
from rfi import catalog  # noqa: E402

LOCKBOX = {s for (src, s), t in catalog.TIERS.items() if src == "hristov" and t == "lockbox"}

SEED = 20261224


def num_eq(a, b, digits=None):
    """Two decimal strings are the same number (optionally only to `digits` significant)."""
    from decimal import Decimal

    da, db = Decimal(a), Decimal(b)
    if digits is None:
        return da == db
    if da == db:
        return True
    return abs(da - db) <= abs(da) * Decimal(10) ** (-(digits - 1))


def ceig(e):
    return complex(float(e[0]), float(e[1]))


def eig_set_dist(A, B):
    """Greedy matching distance between two 4-sets of complex multipliers (relative)."""
    A, B = [ceig(e) for e in A], [ceig(e) for e in B]
    worst = 0.0
    B = list(B)
    for a in A:
        j = min(range(len(B)), key=lambda k: abs(B[k] - a))
        worst = max(worst, abs(B[j] - a) / max(1.0, abs(a)))
        B.pop(j)
    return worst


# ------------------------------------------------------------------------------ files
def check_files():
    out = {}
    d = "3bodystab971"
    a = L._rows(d, "ics_971_100.txt")
    b = L._rows(d, "ics_971_100_num.txt")
    out["stab971_numbered_copy_identical"] = a == b
    seen = {}
    for fname in ("Shubart_S_num.txt", "Intermediate_Moth_num.txt", "Eight_num.txt", "Broucke_num.txt"):
        for t in L._rows(d, fname):
            seen.setdefault(tuple(t), []).append(fname)
    main = {tuple(t) for t in a}
    out["stab971_region_files"] = {
        "rows_total": sum(len(v) for v in seen.values()),
        "distinct_rows": len(seen),
        "rows_in_two_regions": sum(1 for v in seen.values() if len(v) > 1),
        "rows_not_in_main_file": len(set(seen) - main),
        "main_rows_without_region": len(main - set(seen)),
        "is_partition_of_971": len(seen) == 971 and set(seen) == main and all(len(v) == 1 for v in seen.values()),
    }
    # region files keep the T* order of the main file?
    order = {tuple(t): i for i, t in enumerate(a)}
    mono = {}
    for fname in ("Shubart_S_num.txt", "Intermediate_Moth_num.txt", "Eight_num.txt", "Broucke_num.txt"):
        idx = [order[tuple(t)] for t in L._rows(d, fname)]
        mono[fname] = idx == sorted(idx)
    out["stab971_region_files_keep_main_order"] = mono

    def per_orbit(site, sub, pattern, agg_rows):
        n_ok = n_bad = n_missing = 0
        for i, row in enumerate(agg_rows, 1):
            path = L._p(site, sub, pattern % i)
            if not os.path.exists(path):
                n_missing += 1
                continue
            toks = open(path).read().split()
            if len(toks) == 4 and all(num_eq(x, y) for x, y in zip(toks, row)):
                n_ok += 1
            else:
                n_bad += 1
        return {"n": len(agg_rows), "equal": n_ok, "different": n_bad, "missing": n_missing}

    out["per_orbit_files_equal_aggregate_row"] = {
        "3body821/datafiles/solN.txt vs all_150_digits.txt": per_orbit("3body821", "datafiles", "sol%d.txt", L._rows("3body821", "datafiles", "all_150_digits.txt")),
        "3bodychor462/datafiles/solN.txt vs digits180.txt": per_orbit("3bodychor462", "datafiles", "sol%d.txt", L._rows("3bodychor462", "datafiles", "digits180.txt")),
        "3body123/datafiles/solN.txt vs all_150_digits_123.txt": per_orbit("3body123", "datafiles", "sol%d.txt", L._rows("3body123", "datafiles", "all_150_digits_123.txt")),
        "3bodyfree/table/dataN.txt vs sd_80.txt": per_orbit("3bodyfree", "table", "data%d.txt", L._rows("3bodyfree", "sd_80.txt")),
    }
    main = {(t[0], t[1], t[2], t[3]) for t in L._rows("3bodyeuler", "100_12431.txt")}
    out["3bodyeuler_100_free_rows_in_100_12431"] = sum(1 for t in L._rows("3bodyeuler", "100_free.txt") if tuple(t) in main)
    out["3bodyeuler_100_stable_rows_in_100_12431"] = sum(1 for t in L._rows("3bodyeuler", "100_stable.txt") if tuple(t) in main)
    main = {tuple(t) for t in L._rows("3bodyfree", "sol_80.txt")}
    out["3bodyfree_sd_80_rows_in_sol_80"] = sum(1 for t in L._rows("3bodyfree", "sd_80.txt") if tuple(t) in main)
    e = L._rows("3bodysym4860", "euler_100_4860.txt")
    f = L._rows("3bodysym4860", "free_100_4860.txt")
    out["sym4860_euler_and_free_rows_with_identical_Tstar_string"] = sum(1 for x, y in zip(e, f) if num_eq(x[3], y[3]))

    # res_exponents column 1 = max |eigenvalue| of the same row of res_eigen; column 2 = ln
    import mpmath as mp

    # "3bodyfree" was in this tuple until 25 December 2026: its res_eigen.txt and
    # res_exponents.txt are the multipliers of a lock-box subset and are not read here.
    for site in ("3bodysym4860",):
        eig = L._eig_blocks(site, "res_eigen.txt")
        ex = L._rows(site, "res_exponents.txt")
        ok_max = ok_ln = ok_abs = 0
        for i, row in enumerate(ex, 1):
            ab = eig[i]["abs"]
            with mp.workdps(40):
                mx = max(mp.mpf(x) for x in ab)
                ok_max += bool(abs(mx - mp.mpf(row[0])) <= mx * mp.mpf(10) ** -27)
                ok_ln += bool(abs(mp.log(mp.mpf(row[0])) - mp.mpf(row[1])) <= mp.mpf(10) ** -26)
                cal = [mp.sqrt(mp.mpf(e[0]) ** 2 + mp.mpf(e[1]) ** 2) for e in eig[i]["eigenvalues"]]
                ok_abs += all(abs(c - mp.mpf(g)) <= c * mp.mpf(10) ** -26 for c, g in zip(cal, ab))
        out[f"{site}_res_exponents_vs_res_eigen"] = {
            "rows": len(ex),
            "col1_equals_max_abs_eigenvalue_of_same_row": ok_max,
            "col2_equals_ln_col1": ok_ln,
            "abs_block_equals_modulus_of_eigenvalue_block": ok_abs,
        }

    # 17-digit PDF tables against the text files
    pat = re.compile(r"^(\d+)\s*([oO])?\s+(%s)\s+(%s)\s+(%s)\s+(%s)" % ((L._NUM,) * 4))
    for name, rows in (
        ("3body821_table_all.txt", L._rows("3body821", "datafiles", "all_150_digits.txt")),
        ("3bodychor462_table_all.txt", L._rows("3bodychor462", "datafiles", "digits180.txt")),
        ("3body123_table.txt", L._rows("3body123", "datafiles", "all_150_digits_123.txt")),
    ):
        path = L._p("_derived", name)
        if not os.path.exists(path):
            out[f"pdf_{name}"] = "missing (run extract_pdf_text.sh)"
            continue
        n = ok = 0
        seen_n = set()
        for line in open(path, encoding="utf-8", errors="replace"):
            m = pat.match(line.strip())
            if not m:
                continue
            i = int(m.group(1))
            if i in seen_n or i > len(rows):
                continue
            seen_n.add(i)
            n += 1
            ok += all(num_eq(m.group(3 + k), rows[i - 1][k], 15) for k in range(4))
        out[f"pdf_{name}_rows_agree_with_text_file_to_15_digits"] = {"rows_parsed": n, "agree": ok}
    return out


# ----------------------------------------------------------------------------- counts
def check_counts(S):
    out = {}
    for name, recs in S.items():
        from decimal import Decimal

        c = {"n": len(recs), "distinct_Tstar": len({Decimal(r["ic_strings"]["T_star"]) for r in recs}),
             "distinct_Tstar_key40": len({r["derived"]["tstar_key"] for r in recs})}
        c["rows_with_a_same_Tstar_partner"] = sum(1 for r in recs if r["derived"]["same_tstar_ids"])
        sealed = name in LOCKBOX          # no stability count of a lock-box subset
        if not sealed and "eigenvalues" in recs[0]["given"]:
            cls = {}
            for r in recs:
                cls[r["derived"]["stability_class"]] = cls.get(r["derived"]["stability_class"], 0) + 1
            c["class_from_given_eigenvalues"] = cls
        if not sealed and any("linearly_stable" in r["given"] for r in recs):
            c["source_flag_linearly_stable"] = sum(1 for r in recs if r["given"].get("linearly_stable"))
            c["distinct_Tstar_among_flagged_stable"] = len({r["derived"]["tstar_key"] for r in recs if r["given"].get("linearly_stable")})
            if "eigenvalues" in recs[0]["given"]:
                c["flag_vs_class_mismatch"] = sum(1 for r in recs if bool(r["given"]["linearly_stable"]) != r["derived"]["linearly_stable"])
        if not sealed:
            c["with_stability_angles"] = sum(1 for r in recs if "stability_angles" in r["given"])
            c["with_eigenvalues"] = sum(1 for r in recs if "eigenvalues" in r["given"])
        c["with_syzygy_sequence"] = sum(1 for r in recs if "syzygy_sequence" in r["given"] or "half_symbolic_sequence" in r["given"])
        c["with_free_group_word"] = sum(1 for r in recs if "free_group_word" in r["given"])
        out[name] = c
    # syzygy bookkeeping
    s = S["stab971"]
    out["stab971"]["syzygy_len_equals_length_column"] = sum(1 for r in s if len(r["given"]["syzygy_sequence"]) == r["given"]["syzygy_length"])
    s = S["euler12431"]
    out["euler12431"]["syzygy_len_equals_length_plus_1_and_starts_ends_with_2"] = sum(
        1 for r in s
        if len(r["given"]["syzygy_sequence"]) == r["given"]["syzygy_length"] + 1
        and r["given"]["syzygy_sequence"][0] == "2" and r["given"]["syzygy_sequence"][-1] == "2"
    )
    s = S["sym4860_free"]
    ok_len = ok_pal = ok_odd = ok_mid = ok_swap = 0
    for r in s:
        q, h, u = r["given"]["syzygy_sequence"], r["given"]["syzygy_half_length"], str(r["given"]["syzygy_unswapped_body"])
        ok_len += len(q) == 2 * h
        ok_pal += q == q[::-1]
        ok_odd += h % 2 == 1
        ok_mid += q[(h - 1) // 2] == u
        others = [x for x in "123" if x != u]
        bar = {u: u, others[0]: others[1], others[1]: others[0]}
        ok_swap += all(q[i] == bar[q[h - 1 - i]] for i in range(h))
    out["sym4860_free"]["syzygy_properties_of_the_explanation_pdf"] = {
        "len_is_twice_half_length": ok_len, "palindrome_s_i_eq_s_n+1-i": ok_pal, "half_length_odd": ok_odd,
        "middle_symbol_of_first_half_is_unswapped_body": ok_mid, "swap_symmetry_inside_first_half": ok_swap,
    }
    s = [r for r in S["free24582"] if r["given"]["self_dual"]]
    out["free24582"]["self_dual_half_sequence_len_equals_half_length"] = sum(1 for r in s if len(r["given"]["half_symbolic_sequence"]) == r["given"]["half_length"])
    return out


# -------------------------------------------------------------------------- stability
def check_stability(S):
    import mpmath as mp

    out = {}
    for name in ("stab971", "euler12431", "free24582", "chor164_nontriv", "chor164_triv259"):
        if name in LOCKBOX:
            continue
        byid = {r["id"]: r for r in S[name]}
        n = 0
        worst = 0.0
        bad = []
        for r in S[name]:
            for pid in r["derived"]["same_tstar_ids"]:
                if pid < r["id"]:
                    continue
                n += 1
                dist = eig_set_dist(r["given"]["eigenvalues"], byid[pid]["given"]["eigenvalues"])
                worst = max(worst, dist)
                if dist > 1e-9:
                    bad.append([r["id"], pid, dist])
        out[f"{name}_same_Tstar_pairs_have_equal_multipliers"] = {
            "pairs": n, "max_relative_distance": worst, "pairs_differing_by_more_than_1e-9": len(bad), "examples": bad[:10],
        }
    # stab971: angles = arg(lambda) / 2 pi
    worst = 0.0
    for r in S["stab971"]:
        with mp.workdps(50):
            for k, om in enumerate(r["given"]["stability_angles"]):
                e = r["given"]["eigenvalues"][2 * k]
                ang = mp.atan2(mp.mpf(e[1]), mp.mpf(e[0])) / (2 * mp.pi)
                worst = max(worst, float(abs(ang - mp.mpf(om))))
    out["stab971_angle_k_equals_arg_of_eigenvalue_pair_k_over_2pi_max_abs_diff"] = worst
    out["stab971_angle_order"] = {
        "first_angle_larger_than_second": sum(1 for r in S["stab971"] if float(r["given"]["stability_angles"][0]) > float(r["given"]["stability_angles"][1])),
        "all_in_(0,0.5)": all(0 < float(a) < 0.5 for r in S["stab971"] for a in r["given"]["stability_angles"]),
        "min_angle": min(float(a) for r in S["stab971"] for a in r["given"]["stability_angles"]),
        "max_angle": max(float(a) for r in S["stab971"] for a in r["given"]["stability_angles"]),
    }
    mins = [min(float(a) for a in r["given"]["stability_angles"]) for r in S["stab971"]]
    out["stab971_smaller_angle_distribution"] = {
        "below_1e-3": sum(1 for v in mins if v < 1e-3), "below_1e-6": sum(1 for v in mins if v < 1e-6),
        "below_1e-10": sum(1 for v in mins if v < 1e-10), "below_1e-15": sum(1 for v in mins if v < 1e-15),
        "below_1e-20": sum(1 for v in mins if v < 1e-20),
        "note": "an angle of 1e-20 turns means a multiplier pair within about 1e-19 of +1 (numerically marginal)",
    }
    for name in ("fig8sat821", "chor462"):
        mm = [min(float(a) for a in r["given"]["stability_angles"]) for r in S[name] if "stability_angles" in r["given"]]
        out[f"{name}_smaller_angle_distribution"] = {
            "n": len(mm), "below_1e-3": sum(1 for v in mm if v < 1e-3), "below_1e-6": sum(1 for v in mm if v < 1e-6),
            "below_1e-10": sum(1 for v in mm if v < 1e-10), "min": min(mm),
        }
    # order-<=4 resonances k1 w1 + k2 w2 = k0, 0 < |k1|+|k2| <= 4 (the paper says none)
    closest = 1.0
    closest_id = None
    for r in S["stab971"]:
        w1, w2 = (float(a) for a in r["given"]["stability_angles"])
        for k1 in range(-4, 5):
            for k2 in range(-4, 5):
                if 0 < abs(k1) + abs(k2) <= 4:
                    v = k1 * w1 + k2 * w2
                    dist = abs(v - round(v))
                    if dist < closest:
                        closest, closest_id = dist, [r["id"], k1, k2]
    out["stab971_smallest_distance_to_a_resonance_of_order_le_4"] = {"distance": closest, "where": closest_id}
    # the same with 45-digit arithmetic, per row, split by whether omega_1 takes part
    def res_dist(recs, key="stability_angles"):
        rows = []
        with mp.workdps(45):
            for r in recs:
                w1, w2 = (mp.mpf(a) for a in r["given"][key])
                best = {"any": (mp.mpf(1), None), "both_angles_involved": (mp.mpf(1), None), "single_angle": (mp.mpf(1), None)}
                for k1 in range(-4, 5):
                    for k2 in range(-4, 5):
                        if not 0 < abs(k1) + abs(k2) <= 4 or (k1, k2) < (0, 0):
                            continue
                        v = k1 * w1 + k2 * w2
                        dist = abs(v - mp.nint(v))
                        kinds = ["any", "both_angles_involved" if k1 and k2 else "single_angle"]
                        for kind in kinds:
                            if dist < best[kind][0]:
                                best[kind] = (dist, [k1, k2])
                rows.append((r["id"], {k: (float(v[0]), v[1]) for k, v in best.items()}))
        summ = {}
        for kind in ("any", "single_angle", "both_angles_involved"):
            ds = sorted((row[1][kind][0], row[0], row[1][kind][1]) for row in rows)
            summ[kind] = {
                "rows_closer_than_1e-2": sum(1 for x in ds if x[0] < 1e-2),
                "rows_closer_than_1e-3": sum(1 for x in ds if x[0] < 1e-3),
                "rows_closer_than_1e-6": sum(1 for x in ds if x[0] < 1e-6),
                "rows_closer_than_1e-10": sum(1 for x in ds if x[0] < 1e-10),
                "five_closest": [{"id": x[1], "distance": x[0], "k1_k2": x[2]} for x in ds[:5]],
            }
        return summ

    out["stab971_distance_to_resonances_of_order_le_4"] = {
        "definition": "min over integer (k1,k2), 0<|k1|+|k2|<=4, of the distance of k1*w1+k2*w2 from an integer; w1, w2 = the two given angles in file order (turns); 45-digit arithmetic",
        "n_rows": len(S["stab971"]),
        **res_dist(S["stab971"]),
    }

    # same orbit in different sub-sites: multipliers / angles agree
    def key_map(recs):
        m = {}
        for r in recs:
            m.setdefault(r["derived"]["tstar_key"], r)
        return m

    pairs = [("euler12431", "stab971"), ("euler12431", "sym4860_euler"), ("euler12431", "chor164_triv259"),
             ("euler12431", "chor164_nontriv"), ("free24582", "sym4860_free"), ("stab971", "chor164_triv259")]
    for a, b in pairs:
        if a in LOCKBOX or b in LOCKBOX:
            continue
        ma, mb = key_map(S[a]), key_map(S[b])
        common = set(ma) & set(mb)
        dists = [eig_set_dist(ma[k]["given"]["eigenvalues"], mb[k]["given"]["eigenvalues"]) for k in common]
        out[f"multipliers_{a}_vs_{b}_same_Tstar"] = {"common_orbits": len(common), "max_relative_distance": max(dists) if dists else None}
    for a in ("fig8sat821", "chor462"):
        ma, mb = key_map([r for r in S[a] if "stability_angles" in r["given"]]), key_map(S["stab971"])
        common = set(ma) & set(mb)
        worst = 0.0
        for k in common:
            x = sorted(float(v) for v in ma[k]["given"]["stability_angles"])
            y = sorted(float(v) for v in mb[k]["given"]["stability_angles"])
            worst = max(worst, max(abs(p - q) for p, q in zip(x, y)))
        out[f"stability_angles_{a}_vs_stab971_same_Tstar"] = {"common_orbits": len(common), "max_abs_diff": worst}
    return out


# ---------------------------------------------------------------------------- overlap
def check_overlap(S):
    names = list(S)
    tk = {n: {r["derived"]["tstar_key"] for r in S[n]} for n in names}
    ik = {n: {r["derived"]["ic_key"] for r in S[n] if "ic_key" in r["derived"]} for n in names}
    out = {"distinct_orbits_Tstar_40_digits": {n: len(tk[n]) for n in names}, "shared_orbits": {}, "shared_starting_states": {}}
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            c = len(tk[a] & tk[b])
            if c:
                out["shared_orbits"][f"{a} & {b}"] = c
            if ik[a] and ik[b]:
                c = len(ik[a] & ik[b])
                if c:
                    out["shared_starting_states"][f"{a} & {b}"] = c
    small = [n for n in names if n != "euler421562"]
    union = set().union(*[tk[n] for n in small])
    out["distinct_orbits_in_union_without_euler421562"] = len(union)
    out["distinct_orbits_in_union_with_sym4860_counted_once"] = "sym4860_euler and sym4860_free share all 4860 T* keys"
    if "euler421562" in tk:
        out["distinct_orbits_in_union_with_euler421562"] = len(union | tk["euler421562"])
    # stability flags of the same starting state / orbit across sub-sites
    stable_keys = {}
    unstable_keys = {}
    for n in names:
        if n in LOCKBOX:
            continue
        for r in S[n]:
            f = r["given"].get("linearly_stable")
            if f is None and "linearly_stable" in r["derived"]:
                f = r["derived"]["linearly_stable"]
            if f is True:
                stable_keys.setdefault(r["derived"]["tstar_key"], set()).add(n)
            elif f is False:
                unstable_keys.setdefault(r["derived"]["tstar_key"], set()).add(n)
    conflict = sorted(set(stable_keys) & set(unstable_keys))
    out["orbits_flagged_stable_somewhere"] = len(stable_keys)
    out["orbits_flagged_stable_in_one_subset_and_unstable_in_another"] = [
        {"tstar_key": k, "stable_in": sorted(stable_keys[k]), "unstable_in": sorted(unstable_keys[k])} for k in conflict
    ]
    s971 = tk["stab971"]
    not_in_971 = {}
    for n in names:
        if n == "stab971" or n in LOCKBOX:
            continue
        ks = {r["derived"]["tstar_key"] for r in S[n] if r["given"].get("linearly_stable") is True}
        miss = sorted(ks - s971)
        tmap = {r["derived"]["tstar_key"]: r["given"]["T_star"] for r in S[n]}
        not_in_971[n] = {
            "stable_orbits": len(ks), "of_which_absent_from_stab971": len(miss),
            "absent_with_Tstar_below_800": sum(1 for k in miss if tmap[k] < 800),
            "absent_with_Tstar_above_800": sum(1 for k in miss if tmap[k] >= 800),
            "absent_ids": [r["id"] for r in S[n] if r["given"].get("linearly_stable") is True and r["derived"]["tstar_key"] in set(miss)][:60],
        }
    out["stable_orbits_of_other_subsets_vs_stab971"] = not_in_971
    # distinct T* that nevertheless agree to many digits (near-twin orbits), per subset
    from decimal import Decimal

    twins = []
    for n in names:
        if n == "euler421562":
            continue
        recs = sorted(S[n], key=lambda r: Decimal(r["ic_strings"]["T_star"]))
        for a, b in zip(recs, recs[1:]):
            ta, tb = Decimal(a["ic_strings"]["T_star"]), Decimal(b["ic_strings"]["T_star"])
            if ta != tb and (tb - ta) / ta < Decimal("1e-12"):
                twins.append({"subset": n, "ids": [a["id"], b["id"]], "relative_Tstar_gap": float((tb - ta) / ta),
                              "flags_linearly_stable": None if n in LOCKBOX else [a["given"].get("linearly_stable"), b["given"].get("linearly_stable")],
                              "same_key40": a["derived"]["tstar_key"] == b["derived"]["tstar_key"]})
    out["pairs_of_rows_with_different_Tstar_closer_than_1e-12_relative"] = twins
    # same STARTING STATE with different stability flag in two subsets
    flag_by_ic = {}
    for n in names:
        if n in LOCKBOX:
            continue
        for r in S[n]:
            if "ic_key" in r["derived"] and r["given"].get("linearly_stable") is not None:
                flag_by_ic.setdefault(r["derived"]["ic_key"], []).append((r["id"], bool(r["given"]["linearly_stable"])))
    out["same_starting_state_with_conflicting_stability_flags"] = [
        {"ids_and_flags": v} for v in flag_by_ic.values() if len({f for _, f in v}) > 1
    ]
    out["stab971_orbits_by_presence_elsewhere"] = {
        n: len(s971 & tk[n]) for n in names if n != "stab971"
    }
    out["stab971_orbits_found_in_no_other_subset_(excluding_euler421562)"] = len(s971 - set().union(*[tk[n] for n in small if n != "stab971"]))
    return out


# ----------------------------------------------------------------------------- syzygy
def check_syzygy(S, quick=False):
    import numpy as np
    import nbody_util as U

    rng = random.Random(SEED)
    out = {}

    def pick(recs, nfirst, nrand):
        idx = list(range(min(nfirst, len(recs))))
        if len(recs) > nfirst:
            idx += sorted(rng.sample(range(nfirst, len(recs)), min(nrand, len(recs) - nfirst)))
        return [recs[i] for i in idx]

    # Euler files, double precision; only orbits that double precision closes to 1e-7 are scored
    for name, closing in (("stab971", False), ("euler12431", True)):
        m = L.SYZYGY_SYMBOL_TO_BODY_INDEX[name]
        inv = {v: k for k, v in m.items()}
        tested = match = skipped = 0
        bad = []
        for r in pick(S[name], 15, 5 if quick else 45):
            s0 = U.state_from_record(r)
            inner, sT = U.syzygy_sequence(s0, r["period"])
            if not np.max(np.abs(sT - s0)) < 1e-7:
                skipped += 1
                continue
            mine = inv[U.middle_body(s0)] + "".join(inv[k] for k in inner) + (inv[U.middle_body(s0)] if closing else "")
            tested += 1
            if mine == r["given"]["syzygy_sequence"]:
                match += 1
            else:
                bad.append({"id": r["id"], "given": r["given"]["syzygy_sequence"], "computed": mine})
        out[name] = {"scored": tested, "match": match, "skipped_not_closed_in_double": skipped, "mismatches": bad[:10],
                     "symbol_to_body_index": m, "precision": "double, tol 1e-18"}
    # free-fall files, multiprecision (these orbits are too unstable for double)
    for name, key, half in (("sym4860_free", "syzygy_sequence", False), ("free_selfdual236", "half_symbolic_sequence", True)):
        recs = S["sym4860_free"] if name == "sym4860_free" else [r for r in S["free24582"] if r["given"]["self_dual"]]
        m = L.SYZYGY_SYMBOL_TO_BODY_INDEX["sym4860_free" if name == "sym4860_free" else "free24582"]
        inv = {v: k for k, v in m.items()}
        tested = match = 0
        bad = []
        worst_closure = 0.0
        for r in pick(recs, 6, 2 if quick else 10):
            strs, T = L.state_strings(r)
            inner, sT, s0 = U.syzygy_sequence_real(strs, T, prec=268, tol_digits=70, t_end_fraction=0.5 if half else None)
            if not half:
                worst_closure = max(worst_closure, float(max(abs(v) for v in sT - s0)))
            mine = "".join(inv[k] for k in inner)
            tested += 1
            if mine == r["given"][key]:
                match += 1
            else:
                bad.append({"id": r["id"], "given": r["given"][key], "computed": mine})
        out[name] = {"scored": tested, "match": match, "mismatches": bad[:10], "symbol_to_body_index": m,
                     "precision": "heyoka.real 268 bit, tol 1e-70", "interval": "(0, T/2)" if half else "(0, T)",
                     "max_closure_of_scored_orbits": None if half else worst_closure}
    return out


# -------------------------------------------------------------------------- monodromy
def check_monodromy(S, quick=False):
    import numpy as np
    import nbody_util as U

    rng = random.Random(SEED + 1)
    out = {}
    for name in ("stab971", "euler12431", "chor164_triv259", "chor164_nontriv", "sym4860_euler", "free24582"):
        if name in LOCKBOX:               # multipliers of a lock-box subset are not recomputed
            continue
        recs = S[name]
        idx = list(range(10)) + sorted(rng.sample(range(10, len(recs)), 5 if quick else 30))
        rows = []
        for i in idx:
            r = recs[i]
            s0 = U.state_from_record(r)
            M, sT = U.monodromy_double(s0, r["period"])
            clo = float(np.max(np.abs(sT - s0)))
            if not clo < 1e-8:
                continue
            ev = np.linalg.eigvals(M)
            worst_far = 0.0
            worst_near = 0.0
            for e in r["given"]["eigenvalues"]:
                g = ceig(e)
                dist = float(np.min(np.abs(ev - g))) / max(1.0, abs(g))
                if abs(g - 1) > 0.1 and abs(g) > 1e-3:
                    worst_far = max(worst_far, dist)
                else:
                    worst_near = max(worst_near, dist)
            rows.append({"id": r["id"], "closure_double": clo, "max_abs_given": r["derived"]["max_abs_multiplier"],
                         "rel_dist_multipliers_away_from_1": worst_far, "dist_multipliers_near_1_or_tiny": worst_near})
        # outliers of the double-precision comparison are redone in multiprecision
        for x in rows:
            if x["rel_dist_multipliers_away_from_1"] > 1e-5:
                import mpmath as mp

                r = next(q for q in recs if q["id"] == x["id"])
                strs, T = L.state_strings(r)
                Ms, clo = U.monodromy_real(strs, T, prec=268, tol_digits=70)
                with mp.workdps(70):
                    E, _ = mp.eig(mp.matrix([[mp.mpf(v) for v in row] for row in Ms]))
                    worst = mp.mpf(0)
                    for e in r["given"]["eigenvalues"]:
                        g = mp.mpc(e[0], e[1])
                        if abs(g - 1) > 0.1 and abs(g) > 1e-3:
                            worst = max(worst, min(abs(ev - g) for ev in E) / max(1, abs(g)))
                    x["multiprecision_recheck"] = {"closure": clo, "rel_dist_multipliers_away_from_1": float(worst),
                                                   "precision": "heyoka.real 268 bit, tol 1e-70; mpmath.eig at 70 digits"}
        far = [x["rel_dist_multipliers_away_from_1"] for x in rows]
        out[name] = {
            "tried": len(idx), "scored_(double_closure<1e-8)": len(rows),
            "max_rel_dist_multipliers_away_from_1": max(far) if far else None,
            "n_within_1e-5": sum(1 for v in far if v < 1e-5),
            "outliers_rechecked_in_multiprecision": [
                {"id": x["id"], "double": x["rel_dist_multipliers_away_from_1"], **x["multiprecision_recheck"]}
                for x in rows if "multiprecision_recheck" in x
            ],
            "max_dist_multipliers_near_1_or_tiny": max((x["dist_multipliers_near_1_or_tiny"] for x in rows), default=None),
            "rows": rows,
        }
    out["note"] = (
        "double precision; every given multiplier is matched to the nearest eigenvalue of the 12x12 monodromy "
        "matrix. Multipliers within 0.1 of 1 are reported separately because the eight trivial unit eigenvalues "
        "sit in Jordan blocks and scatter numerically; tiny multipliers (1/lambda of a large one) are lost in double."
    )
    return out


# ------------------------------------------------------------------------------ twins
def check_twins(S, quick=False):
    import numpy as np
    import heyoka as hy
    import nbody_util as U

    out = {"rows": []}
    e, f = S["sym4860_euler"], S["sym4860_free"]
    prec, tol = 368, 100
    for i in ([0, 1] if quick else [0, 1, 2, 6, 13, 27]):
        strs, T = L.state_strings(e[i])
        r = lambda s: hy.real(s, prec)
        st0 = np.array([r(s) for s in strs])
        ta = hy.taylor_adaptive(U.equations(), st0.copy(), tol=r(f"1e-{tol}"), fp_type=hy.real, prec=prec)
        ta.propagate_until(r(T) / r("4"))
        s = ta.state
        vmax = float(max(abs(v) for v in s[6:]))
        sides_e = sorted(float(np.sqrt((s[2 * a] - s[2 * b]) ** 2 + (s[2 * a + 1] - s[2 * b + 1]) ** 2)) for a, b in ((0, 1), (0, 2), (1, 2)))
        q = f[i]["q0"]
        sides_f = sorted(math.hypot(q[a][0] - q[b][0], q[a][1] - q[b][1]) for a, b in ((0, 1), (0, 2), (1, 2)))
        alpha = e[i]["derived"]["energy"] / f[i]["derived"]["energy"]  # r_free = alpha * r_euler
        out["rows"].append({
            "row": i + 1,
            "max_abs_velocity_of_euler_state_at_T_over_4": vmax,
            "scale_alpha_from_energies": alpha,
            "max_rel_diff_sorted_sides_(alpha*euler_triangle_at_T/4)_vs_free_triangle": max(abs(alpha * a - b) / b for a, b in zip(sides_e, sides_f)),
            "rel_diff_T_free_vs_alpha^1.5_T_euler": abs(alpha ** 1.5 * e[i]["period"] - f[i]["period"]) / f[i]["period"],
        })
    out["precision"] = f"heyoka.real {prec} bit, tol 1e-{tol}; side and period comparisons in double"
    return out


# -------------------------------------------------------------------- half-period image
def half_period_image(rec, prec, tol_digits, full_closure=False):
    """Integrate an Euler starting state for T/2 in multiprecision.  The state there is again
    an Euler configuration (Montgomery's half-period property).  Rescale it to the standard
    one (outer bodies at distance 1 from the middle body) and return the implied parameters
    (|vx'|, |vy'|, T') as decimal strings, plus diagnostics.  If full_closure, also continue
    to T and report the closure error."""
    import numpy as np
    import heyoka as hy
    import mpmath as mp
    import nbody_util as U

    strs, T = L.state_strings(rec)
    r = lambda s: hy.real(s, prec)
    st0 = np.array([r(s) for s in strs])
    ta = hy.taylor_adaptive(U.equations(), st0.copy(), tol=r(f"1e-{tol_digits}"), fp_type=hy.real, prec=prec)
    ta.propagate_until(r(T) / r("2"))
    dps = int(prec * 0.30103) - 2
    out = {}
    with mp.workdps(dps + 5):
        s = [mp.mpf(str(v)) for v in ta.state]
        k = U.middle_body([float(v) for v in s])
        i, j = [m for m in range(3) if m != k]
        ex, ey = s[2 * j] - s[2 * i], s[2 * j + 1] - s[2 * i + 1]
        dist = mp.sqrt(ex * ex + ey * ey)
        d = dist / 2
        ex, ey = ex / dist, ey / dist
        # how well is it an Euler configuration: middle body at the centre, equal outer velocities
        mid_off = mp.sqrt((s[2 * k] - (s[2 * i] + s[2 * j]) / 2) ** 2 + (s[2 * k + 1] - (s[2 * i + 1] + s[2 * j + 1]) / 2) ** 2)
        dv = mp.sqrt((s[6 + 2 * i] - s[6 + 2 * j]) ** 2 + (s[7 + 2 * i] - s[7 + 2 * j]) ** 2)
        vpar = s[6 + 2 * i] * ex + s[7 + 2 * i] * ey
        vper = -s[6 + 2 * i] * ey + s[7 + 2 * i] * ex
        out["middle_body_index_at_half_period"] = k
        out["half_distance_of_outer_bodies"] = mp.nstr(d, 30)
        out["euler_defect_middle_body_offset"] = float(mid_off)
        out["euler_defect_outer_velocity_difference"] = float(dv)
        out["image_vx"] = mp.nstr(abs(vpar) * mp.sqrt(d), dps)
        out["image_vy"] = mp.nstr(abs(vper) * mp.sqrt(d), dps)
        out["image_T"] = mp.nstr(mp.mpf(T) / d ** (mp.mpf(3) / 2), dps)
    if full_closure:
        ta.propagate_until(r(T))
        out["closure_full_period"] = float(max(abs(v) for v in ta.state - st0))
    out["prec_bits"], out["tol_digits"] = prec, tol_digits
    return out


def check_near_equal_tstar(S, quick=False):
    """Are two rows with almost equal T* the two starting states of ONE solution?

    Controls: a pair with exactly equal T* (expected: yes) and a published 'special pair'
    of a stable orbit and its hyperbolic-elliptic twin (expected: no).  Then the pair
    fig8sat821-0607 / -0608, whose T* agree to 50 digits and differ after that.
    """
    import mpmath as mp

    f = {r["id"]: r for r in S["fig8sat821"]}
    cases = [
        ("control_exactly_equal_Tstar", "hristov-fig8sat821-0603", "hristov-fig8sat821-0604", 368, 100),
        ("control_published_twin_pair", "hristov-fig8sat821-0601", "hristov-fig8sat821-0602", 368, 100),
        ("Tstar_equal_to_50_digits_only", "hristov-fig8sat821-0607", "hristov-fig8sat821-0608", 500, 140),
        ("Tstar_equal_to_50_digits_only_reverse", "hristov-fig8sat821-0608", "hristov-fig8sat821-0607", 500, 140),
    ]
    if quick:
        cases = cases[:1]
    out = {}
    for label, ia, ib, prec, tol in cases:
        a, b = f[ia], f[ib]
        img = half_period_image(a, prec, tol, full_closure=True)
        with mp.workdps(160):
            res = {}
            for key, name in (("image_vx", "vx"), ("image_vy", "vy"), ("image_T", "T")):
                x, own, oth = mp.mpf(img[key]), mp.mpf(a["ic_strings"][name]), mp.mpf(b["ic_strings"][name])
                res[f"rel_diff_{name}_image_vs_other_row"] = float(abs(x - oth) / abs(oth))
                res[f"rel_diff_{name}_image_vs_own_row"] = float(abs(x - own) / abs(own))
            ta, tb = mp.mpf(a["ic_strings"]["T_star"]), mp.mpf(b["ic_strings"]["T_star"])
            res["relative_Tstar_gap_of_the_two_rows"] = float(abs(ta - tb) / ta)
        res.update({k: v for k, v in img.items() if not k.startswith("image_")})
        res["from"], res["other"] = ia, ib
        out[label] = res
        print("  near-equal T*:", label, json.dumps(res), flush=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-large", action="store_true", help="do not load the 421,562-row file")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--sections", default="", help="comma list; recompute only these and keep the rest of an existing output file")
    ap.add_argument("--out", default=os.path.join(HERE, "crosscheck.json"))
    args = ap.parse_args()
    import heyoka as hy

    t0 = time.time()
    res = {"meta": {"created_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "heyoka": hy.__version__, "seed": SEED,
                    "tstar_key": "T* string rounded to 40 significant digits", "ic_key": "vx and vy rounded to 25 significant digits"}}
    S = {n: catalog.load("hristov", n) for n in L.PRIMARY_SUBSETS}   # lock-box subsets come stripped
    only = [x for x in args.sections.split(",") if x]
    if only and os.path.exists(args.out):
        old = json.load(open(args.out))
        for k, v in old.items():
            # "_stripped_copy" marks a copy written by data/strip_sealed_copies.py; a new output
            # of this script is not such a copy and must not carry the mark
            if k not in ("meta", "_stripped_copy"):
                res[k] = v
        res["meta"]["sections_recomputed_later"] = {**old.get("meta", {}).get("sections_recomputed_later", {}),
                                                    **{k: res["meta"]["created_utc"] for k in only}}
        res["meta"]["created_utc"] = old.get("meta", {}).get("created_utc", res["meta"]["created_utc"])
    want = lambda name: not only or name in only
    if want("files"):
        res["files"] = check_files(); print("files done", time.time() - t0, flush=True)
    if want("counts"):
        res["counts"] = check_counts(S); print("counts done", time.time() - t0, flush=True)
    if want("stability"):
        res["stability"] = check_stability(S); print("stability done", time.time() - t0, flush=True)
    if want("syzygy"):
        res["syzygy"] = check_syzygy(S, args.quick); print("syzygy done", time.time() - t0, flush=True)
    if want("monodromy"):
        res["monodromy"] = check_monodromy(S, args.quick); print("monodromy done", time.time() - t0, flush=True)
    if want("twins"):
        res["twins"] = check_twins(S, args.quick); print("twins done", time.time() - t0, flush=True)
    if want("near_equal_tstar"):
        res["near_equal_tstar"] = check_near_equal_tstar(S, args.quick); print("near-equal T* done", time.time() - t0, flush=True)
    if want("overlap"):
        if not args.skip_large:
            S["euler421562"] = L.load("euler421562")
        res["overlap"] = check_overlap(S); print("overlap done", time.time() - t0, flush=True)
    res["meta"]["wall_seconds"] = time.time() - t0
    with open(args.out, "w") as fh:
        json.dump(res, fh, indent=1)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
