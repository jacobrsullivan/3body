"""Join the labeller's results with the published Sofia values and write the audit tables.

    .env/bin/python experiments/010_label_audit/s02_compare.py

Reads results/010_label_audit/runs/*.jsonl (written by s01_run_ladder.py), same_state/*.jsonl
(s00) and the catalogue. Writes into results/010_label_audit/:
  audit_records.csv   one row per audited record (our verdict, margin, error, rung, closure, run
                      time; published indices and margin; agreement; relative differences)
  tables.json         every table below as data
  tables.md           the same as Markdown (pasted into the README)
Uses mpmath at 60 digits for the published values; no integration is done here.
"""
import collections
import csv
import json
import math

import mpmath as mp
import numpy as np

import audit_lib as A
from rfi import labels

BIN_EDGES = [0.0] + [10.0 ** k for k in range(-30, 1, 3)] + [math.inf]


def bin_label(x):
    ax = abs(x)
    for lo, hi in zip(BIN_EDGES[:-1], BIN_EDGES[1:]):
        if lo <= ax < hi:
            if lo == 0.0:
                return "< 1e-30"
            if hi == math.inf:
                return ">= 1"
            return f"1e{int(round(math.log10(lo)))} .. 1e{int(round(math.log10(hi)))}"
    return "?"


BIN_ORDER = ["< 1e-30"] + [f"1e{k} .. 1e{k + 3}" for k in range(-30, 0, 3)] + [">= 1"]


def our_indices(run):
    """Indices of a run as mpmath numbers (from the full-precision coefficient strings)."""
    c = [mp.mpf(x) for x in run["coeffs_str"]]
    return labels._mp_margin(tuple(c))


def compare_indices(run, ref):
    """(max relative difference of the indices, relative difference of the margin, max relative
    difference of the stability angles or None)."""
    with mp.workdps(A.REF_DPS + 10):
        mg, rho = our_indices(run)
        pub = [mp.mpc(mp.mpf(re), mp.mpf(im)) for re, im in ref["rho"]]
        ours = sorted((mp.mpc(z) for z in rho), key=lambda z: (mp.re(z), mp.im(z)))
        pub = sorted(pub, key=lambda z: (mp.re(z), mp.im(z)))
        d_rho = max(abs(a - b) / max(1, abs(b)) for a, b in zip(ours, pub))
        pm = mp.mpf(ref["margin_str"])
        d_m = abs(mg - pm) / abs(pm) if pm != 0 else mp.inf
        d_ang = None
        if ref["angles"] and len(ref["angles"]) == len(rho) and all(mp.im(z) == 0 and abs(z) <= 2 for z in rho):
            mine = sorted(mp.acos(mp.re(z) / 2) / (2 * mp.pi) for z in rho)
            theirs = sorted(mp.mpf(x) for x in ref["angles"])
            d_ang = max(abs(a - b) / b for a, b in zip(mine, theirs))
        return float(d_rho), float(min(d_m, mp.mpf("1e300"))), (float(d_ang) if d_ang is not None else None)


def first_decision(st):
    """(rung, verdict) of the first rung at which the ladder decided, or (None, 'undecided')."""
    for d in st.get("decisions", []):
        if d[1] in ("stable", "unstable"):
            return d[0], d[1]
    return None, "undecided"


def legacy_rules(lo, hi):
    """Decisions of two earlier rule sets from two double runs started from the SAME state.
    v0 (original version of the module): closure <= 1e-6, same sign, |m| > 10 |difference|; else
    'unstable' if the spectral radius exceeds 10 in both runs.
    v0s: the same without the spectral-radius shortcut.
    v1: v0s, else 'unstable' if both margins are negative and the largest multiplier modulus
    exceeds 100 in both runs and the two values agree within a factor 2 (the shortcut of this
    version WITHOUT its closure condition)."""
    if not (lo.get("ok", True) and hi.get("ok", True)):
        return "undecided", "undecided", "undecided"
    m, err = hi["margin"], abs(lo["margin"] - hi["margin"])
    base = "undecided"
    if hi["closure"] <= 1e-6 and (lo["margin"] > 0) == (m > 0) and abs(m) > 10 * err:
        base = "stable" if m > 0 else "unstable"
    v0 = base
    if v0 == "undecided" and min(lo.get("spectral_radius", 0), hi.get("spectral_radius", 0)) > 10:
        v0 = "unstable"
    v1 = base
    la, lb = lo.get("lam_max", 0.0), hi.get("lam_max", 0.0)
    if v1 == "undecided" and m < 0 and lo["margin"] < 0 and min(la, lb) > 100 and max(la, lb) <= 2 * min(la, lb):
        v1 = "unstable"
    return v0, base, v1


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join(["---"] * len(header)) + "|"]
    out += ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]
    return "\n".join(out)


def fmt(x, digits=2):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "-"
    return f"{x:.{digits}e}"


if __name__ == "__main__":
    rows = []
    # the same starting state in the 971 database (40-digit published angles), for cross-reference
    in971 = {}
    for rec in A.audit_records("stab971"):
        in971[rec["derived"]["ic_key"]] = (rec["id"], A.published_reference(rec)["margin"])
    for subset in A.SUBSETS:
        state = A.latest_state(subset)
        same = {}
        f = A.OUT / "same_state" / f"{subset}.jsonl"
        if f.exists():
            same = {json.loads(l)["id"]: json.loads(l)["run"] for l in f.read_text().splitlines() if l.strip()}
        for rec in A.audit_records(subset):
            st = state.get(rec["id"])
            if st is None:
                continue
            ref = A.published_reference(rec)
            g = rec["given"]
            flag = g.get("linearly_stable")
            runs = st.get("runs", [])
            dbl = A.double_runs(st)
            hi = dbl[-1] if dbl else {}
            good = [r for r in runs if r.get("ok", True)]
            last = good[-1] if good else None
            r0_rung, r0_verdict = (st["decisions"][0][0], st["decisions"][0][1]) if st.get("decisions") else (None, "error")
            dec_rung, dec_verdict = first_decision(st)
            row = {
                "id": rec["id"], "subset": subset, "tstar": float(g["T_star"]), "period": rec["period"],
                "flag_stable": flag,
                "verdict": st["verdict"], "decided_by": st.get("decided_by"), "margin": st.get("margin"),
                "margin_err": st.get("margin_err"), "rung": st.get("rung"), "prec": st.get("prec"),
                "closure": st.get("closure"), "seconds": st.get("seconds"),
                "cpu_seconds": sum(r.get("cpu_seconds", 0.0) for r in runs),
                "verdict_rung0": st["decisions"][0][1] if st.get("decisions") else "error",
                "decided_at_rung": dec_rung,
                "nsteps": next((r.get("nsteps") for r in reversed(runs) if r.get("nsteps")), None),
                "nsteps_double": hi.get("nsteps"),
                "jac_max": last.get("jac_max") if last else None,
                "lam_max": last.get("lam_max") if last else None,
                "closure_double": hi.get("closure"),
                "pair_diff_double": A.pair_diff_double(st),
                "err_rung0": st["decisions"][0][3] if st.get("decisions") else None,
                "margin_double": hi["margin"] if hi.get("ok") else None,
                "jac_max_double": hi.get("jac_max"),
                "recip_defect": last.get("recip_defect") if last else None,
                "symplectic_defect": last.get("symplectic_defect") if last else None,
                "ic_origin": st.get("ic_origin", ""),
            }
            for k in range(1, len(labels.LADDER)):
                r = next((x for x in runs if x.get("prec") == labels.LADDER[k]), None)
                row[f"margin_p{labels.LADDER[k]}"] = r["margin"] if r and r.get("ok") else None
                row[f"cpu_p{labels.LADDER[k]}"] = r.get("cpu_seconds") if r else None
                row[f"closure_p{labels.LADDER[k]}"] = r["closure"] if r and r.get("ok") else None
            if ref is not None:
                row.update({"pub_origin": ref["origin"], "pub_digits": ref["digits"], "pub_kinds": ref["kinds"],
                            "pub_margin": ref["margin"], "pub_margin_rel_unc": ref["margin_rel_unc"],
                            "pub_stable": ref["stable"], "pub_lam_max": ref["lam_max"],
                            "pub_rho": ";".join(f"{a}{'+' if not b.startswith('-') else ''}{b}i" if b != "0.0" else a
                                                for a, b in ref["rho"]),
                            "pub_angles": ";".join(ref["angles"])})
                if last is not None and "coeffs_str" in last:
                    d_rho, d_m, d_ang = compare_indices(last, ref)
                    row.update({"rel_diff_rho": d_rho, "rel_diff_margin": d_m, "rel_diff_angle": d_ang})
                ref_stable = ref["stable"]
            else:
                ref_stable = flag            # only the source's stable / not-stable flag
            if subset != "stab971" and rec["derived"].get("ic_key") in in971:
                row["same_state_in_stab971"], row["stab971_published_margin"] = in971[rec["derived"]["ic_key"]]
            sp = g.get("special_pair")
            if sp:
                row["special_pair_role"], row["special_pair_partner"] = sp["role"], sp["partner_label"]
            row["ref_kind"] = "published multipliers or angles" if ref is not None else "source flag only"
            row["ref_stable"] = ref_stable
            if st["verdict"] in ("stable", "unstable") and ref_stable is not None:
                row["agree"] = "agree" if (st["verdict"] == "stable") == bool(ref_stable) else "DISAGREE"
            else:
                row["agree"] = st["verdict"] if ref_stable is not None else "no reference"
            if row["verdict_rung0"] in ("stable", "unstable") and ref_stable is not None:
                row["agree_rung0"] = "agree" if (row["verdict_rung0"] == "stable") == bool(ref_stable) else "DISAGREE"
            else:
                row["agree_rung0"] = row["verdict_rung0"]
            if flag is not None and st["verdict"] in ("stable", "unstable"):
                row["agree_flag"] = "agree" if (st["verdict"] == "stable") == bool(flag) else "DISAGREE"
            if rec["id"] in same and dbl:
                v0, v0s, v1 = legacy_rules(dbl[0], same[rec["id"]])
                row["legacy_v0"], row["legacy_v0_no_shortcut"], row["legacy_v1_no_closure"] = v0, v0s, v1
            rows.append(row)

    cols = sorted({k for r in rows for k in r}, key=lambda k: (k not in ("id", "subset"), k))
    with open(A.OUT / "audit_records.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)

    T, md = {}, []
    C = collections.Counter

    # ---- 1. per subset
    t = []
    for subset in A.SUBSETS:
        sel = [r for r in rows if r["subset"] == subset]
        if not sel:
            continue
        c0, c = C(r["agree_rung0"] for r in sel), C(r["agree"] for r in sel)
        t.append([subset, len(sel), sum(r["ref_kind"].startswith("published") for r in sel),
                  c0["agree"], c0["DISAGREE"], c0["undecided"],
                  c["agree"], c["DISAGREE"], c["undecided"], c["error"] + c["no reference"],
                  sum(r["rung"] is not None and r["rung"] > 0 for r in sel)])
    T["per_subset"] = t
    md.append("### Agreement of the verdict per subset\n\n"
              "Reference: the sign of the published margin; for records with only a source flag, the flag.\n\n" + md_table(
        ["subset", "records", "with published multipliers or angles", "rung 0: agree", "rung 0: disagree",
         "rung 0: undecided", "final: agree", "final: disagree", "final: undecided", "error / no reference",
         "taken above rung 0"], t))

    # ---- 2. by published margin (records with published multipliers or angles)
    groups = [("all subsets", lambda r: True)] + [(sub, (lambda r, sub=sub: r["subset"] == sub)) for sub in A.SUBSETS]
    for label, pred in groups:
        t = []
        for sign, sname in ((1, "published linearly stable"), (-1, "published unstable")):
            for b in BIN_ORDER:
                sel = [r for r in rows if pred(r) and r.get("pub_margin") is not None
                       and (r["pub_margin"] > 0) == (sign > 0) and bin_label(r["pub_margin"]) == b]
                if not sel:
                    continue
                c0, c = C(r["agree_rung0"] for r in sel), C(r["agree"] for r in sel)
                above = [r for r in sel if (r["rung"] or 0) > 0]
                ca = C(r["agree"] for r in above)
                t.append([sname, b, len(sel), c0["agree"], c0["DISAGREE"], c0["undecided"],
                          len(above), ca["agree"], ca["DISAGREE"], ca["undecided"],
                          c["agree"], c["DISAGREE"], c["undecided"]])
        T[f"by_margin_{label}"] = t
        md.append(f"### Agreement by size of the published margin ({label})\n\n" + md_table(
            ["published", "|published margin|", "records", "rung 0: agree", "rung 0: disagree", "rung 0: undecided",
             "taken above rung 0", "of those: agree", "disagree", "still undecided",
             "final: agree", "final: disagree", "final: undecided"], t))

    # ---- 3. accuracy of the indices where a multiprecision run exists
    t = []
    for subset in A.SUBSETS:
        for name, pred in (("decided in double", lambda r: r["rung"] == 0 and r["agree"] == "agree"),
                           ("decided above rung 0", lambda r: (r["rung"] or 0) > 0 and r["agree"] == "agree")):
            sel = [r for r in rows if r["subset"] == subset and pred(r) and r.get("rel_diff_rho") is not None]
            if not sel:
                continue
            dr = np.array([r["rel_diff_rho"] for r in sel])
            dm = np.array([r["rel_diff_margin"] for r in sel])
            da = np.array([r["rel_diff_angle"] for r in sel if r.get("rel_diff_angle") is not None])
            t.append([subset, name, len(sel), fmt(float(np.median(dr))), fmt(float(dr.max())),
                      fmt(float(np.median(dm))), fmt(float(dm.max())),
                      fmt(float(np.median(da))) if len(da) else "-", fmt(float(da.max())) if len(da) else "-"])
    T["index_accuracy"] = t
    md.append("### Relative difference from the published values (records whose verdict agrees)\n\n" + md_table(
        ["subset", "group", "records", "indices: median", "indices: max", "margin: median", "margin: max",
         "angles: median", "angles: max"], t))

    # ---- 4. disagreements
    dis = [r for r in rows if r["agree"] == "DISAGREE" or r["agree_rung0"] == "DISAGREE" or r.get("agree_flag") == "DISAGREE"]
    T["disagreements"] = [{k: r.get(k) for k in ("id", "subset", "tstar", "flag_stable", "pub_margin", "pub_margin_rel_unc",
                                                  "pub_kinds", "verdict", "verdict_rung0", "decided_by", "margin", "margin_err",
                                                  "rung", "prec", "closure", "agree", "agree_rung0", "agree_flag",
                                                  "rel_diff_rho", "rel_diff_margin", "same_state_in_stab971",
                                                  "stab971_published_margin")} for r in dis]
    md.append("### Disagreements (any rung, against published values or flags)\n\n" + (md_table(
        ["id", "T*", "source flag", "published margin", "our verdict", "by", "our margin", "error", "bits", "closure",
         "vs reference (published values; the flag where nothing else is published)", "vs flag", "rung 0",
         "same starting state in stab971 (published margin there)"],
        [[r["id"], f'{r["tstar"]:.1f}', r["flag_stable"], fmt(r.get("pub_margin")), r["verdict"], r["decided_by"],
          fmt(r["margin"]), fmt(r["margin_err"]), r["prec"], fmt(r["closure"]), r["agree"], r.get("agree_flag", "-"),
          r["agree_rung0"],
          f'{r["same_state_in_stab971"]} ({fmt(r["stab971_published_margin"])})' if r.get("same_state_in_stab971") else "-"]
         for r in dis]) if dis else "None."))

    # ---- 4b. special pairs (a linearly stable orbit and its hyperbolic-elliptic twin)
    t = []
    for subset in ("fig8sat821", "chor462"):
        for r in sorted((r for r in rows if r["subset"] == subset and r.get("special_pair_role")), key=lambda r: (r["tstar"], r["id"])):
            t.append([r["id"], f'{r["tstar"]:.4f}', r["special_pair_role"], r["special_pair_partner"],
                      fmt(r.get("pub_margin"), 4), r["verdict"], fmt(r["margin"], 4), fmt(r["margin_err"], 1), r["prec"], r["agree"]])
    T["special_pairs"] = t
    c = C(x[-1] for x in t)
    md.append("### Special pairs of fig8sat821 and chor462 (a linearly stable orbit and its hyperbolic-elliptic twin; roles as published)\n\n" + md_table(
        ["id", "T*", "published role", "partner row", "published margin", "our verdict", "our margin", "error", "bits",
         "against published"], t) + f"\n\nRecords: {len(t)}; " + ", ".join(f"{k}: {v}" for k, v in sorted(c.items())) + ".")

    # ---- 5. same-state pair (first version of rung 0) against published
    t = []
    for subset in A.SUBSETS:
        sel = [r for r in rows if r["subset"] == subset and "legacy_v0" in r and r["ref_stable"] is not None]
        if not sel:
            continue
        for key, name in (("legacy_v0", "original version (same state, spectral-radius shortcut)"),
                          ("legacy_v0_no_shortcut", "same state, no shortcut"),
                          ("legacy_v1_no_closure", "same state, large-multiplier shortcut of this version without its closure condition"),
                          ("verdict_rung0", "this version (three runs, states one unit in the last place apart, scaled error)")):
            dec = [r for r in sel if r[key] in ("stable", "unstable")]
            wrong = [r for r in dec if (r[key] == "stable") != bool(r["ref_stable"])]
            t.append([subset, name, len(sel), len(dec), len(wrong)])
    T["rung0_rules"] = t
    md.append("### Rung 0 rules compared (double precision only)\n\n" + md_table(
        ["subset", "rule", "records", "decided", "decided wrongly"], t))

    # ---- 6. rung at which the ladder decided, and CPU cost
    t = []
    for subset in A.SUBSETS:
        sel = [r for r in rows if r["subset"] == subset]
        c = C((r["decided_at_rung"] if r["decided_at_rung"] is not None else f'undecided after rung {r["rung"]}') for r in sel)
        t.append([subset] + [c.get(k, 0) for k in range(len(labels.LADDER))]
                 + [sum(v for k, v in c.items() if isinstance(k, str))])
    T["decided_at_rung"] = t
    md.append("### Rung at which the verdict was decided\n\n" + md_table(
        ["subset"] + [f"rung {k} ({'double' if b == 0 else str(b) + ' bits'})" for k, b in enumerate(labels.LADDER)]
        + ["undecided at the rung reached"], t))

    t = []
    for k in range(1, len(labels.LADDER)):
        P = labels.LADDER[k]
        per = [r[f"cpu_p{P}"] / r["nsteps_double"] * 1e3 for r in rows
               if r.get(f"cpu_p{P}") and r.get("nsteps_double")]
        if per:
            t.append([P, len(per), f"{np.median(per):.2f}", f"{np.quantile(per, 0.1):.2f}", f"{np.quantile(per, 0.9):.2f}",
                      f'{sum(r[f"cpu_p{P}"] for r in rows if r.get(f"cpu_p{P}")):.0f}'])
    T["cpu_per_step"] = t
    md.append("### CPU time of the multiprecision runs\n\n" + md_table(
        ["bits", "runs", "CPU ms per double-precision step: median", "10 %", "90 %", "total CPU s"], t))

    (A.OUT / "tables.json").write_text(json.dumps(T, indent=1, default=str))
    (A.OUT / "tables.md").write_text("\n\n".join(md) + "\n")
    print("\n\n".join(md))
    print(f"\n{len(rows)} records -> {A.OUT / 'audit_records.csv'}")
