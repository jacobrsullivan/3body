"""Experiment 117, step 4: is N3 a property of the orbit? Summary of the definitional checks.

DEVELOPMENT PHASE, exploratory. Reads orbit_table.csv (step 3), the section files (step 1) and
checks_raw.json (step 2). Integrates nothing.

  a  starting phase: six orbits from five phases; all 362 orbits over 16 sections; 8 against 16
     (and 64, when sections64/ exists) sections
  b  integrator tolerance (1e-15 against 1e-18)
  c  normalisation of the mode vectors; numbering of the bodies; units
  d  multiple covers (R3, pilot1): the record against one circuit
  e  small divisors: which resonance vector gives h3_max, how small its divisor is, whether one
     vector alone sets the value; on the Lagrange set, whether N3 restates "the slow angle is
     small"; the lines that rho_geo already counts

Run from the campaign folder (about 20 seconds, one process):
    .env/bin/python -B experiments/117_validity_cap/c04_definition.py
Writes results/117_validity_cap/definition.json.
"""
from __future__ import annotations

import json
import math

import c_lib as CL
import validity_cap as VC
from c_lib import V, np

FORMS = ("N3", "N2", "N23", "N3c", "N3_norm_start", "N3_worst", "N3_typ", "N3x_worst", "N3x_typ")


def pct(v, qs=(50, 84, 100)):
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    return [float(np.percentile(v, q)) for q in qs] if len(v) else [math.nan] * len(qs)


def mode_map(om_rec, om_one, K):
    """How the modes of a record of K circuits are labelled against those of one circuit:
    (perm, sign) with om_rec[j] = sign[j] K om_one[perm[j]] modulo 1. A sign -1 means that the
    record's mode amplitude is the complex conjugate of the circuit's."""
    def close(a, b):
        d = (a - b) % 1.0
        return min(d, 1.0 - d) < 1e-6
    for perm in ((0, 1), (1, 0)):
        sg = []
        for j in range(2):
            x = K * om_one[perm[j]]
            sg.append(1 if close(x, om_rec[j]) else -1 if close(-x, om_rec[j]) else 0)
        if 0 not in sg:
            return perm, sg
    raise RuntimeError("the angles of the record are not K times those of one circuit")


def k_to_record(k, perm, sg):
    """The resonance vector of a monomial of one circuit, in the record's labelling."""
    out = [0, 0]
    for j in range(2):
        out[j] = sg[j] * k[perm[j]]
    if out[0] < 0 or (out[0] == 0 and out[1] < 0):
        out = [-out[0], -out[1]]
    return out


def main():
    import pandas as pd
    print(CL.BANNER, flush=True)
    tab = pd.read_csv(CL.OUT / "orbit_table.csv")
    raw = json.loads((CL.OUT / "checks_raw.json").read_text())
    kap = {(r["set"], r["id"]): r["kappa_exact"] for _, r in tab.iterrows()}
    out = {"banner": CL.BANNER}

    # ------------------------------------------------------------------ a: starting phase
    six = []
    for r in raw["rows"]:
        if r["kind"] != "six":
            continue
        if (r["set"], r["id"]) not in kap:
            if "--partial" in __import__("sys").argv:
                continue
            raise SystemExit("orbit_table.csv is incomplete; --partial for a trial run")
        k = kap[(r["set"], r["id"])]
        e = {"set": r["set"], "id": r["id"], "phases": raw["phases"]}
        for ch in ("default", "norm"):
            h3 = [x[ch]["h3"] for x in r["rows"] if x["tol"] == 1e-18]
            h2 = [x[ch]["h2"] for x in r["rows"] if x["tol"] == 1e-18]
            h3l = [x[ch]["h3"] for x in r["rows"] if x["tol"] == 1e-15]
            e[ch] = {"h3_max": h3, "h2_max": h2, "N3": [VC.N3(h, k) for h in h3], "N2": [VC.N2(h, k) for h in h2],
                     "largest N3 / smallest N3": math.sqrt(max(h3) / min(h3)), "largest N2 / smallest N2": max(h2) / min(h2),
                     "resonance vector of h3_max": [x[ch]["k3"] for x in r["rows"] if x["tol"] == 1e-18],
                     "tolerance 1e-15 against 1e-18, largest relative difference of h3_max": float(max(abs(a / b - 1) for a, b in zip(h3l, h3)))}
        e["normalisation"] = r.get("normalisation")
        six.append(e)
    A = {"six orbits, five starting phases": six}
    sp = {}
    for s in CL.ALL_SETS:
        t = tab[tab["set"] == s]
        e = {"orbits": int(len(t))}
        for ch in ("default", "norm"):
            spread3 = 0.5 * np.log10(t[f"h3_{ch}_worst"] / t[f"h3_{ch}_best"])
            spread2 = np.log10(t[f"h2_{ch}_worst"] / t[f"h2_{ch}_best"])
            e[ch] = {"log10(largest N3 / smallest N3) over 16 sections: median, 84 %, largest": pct(spread3),
                     "orbits where N3 changes by more than a factor 2 along the orbit": int((spread3 > math.log10(2)).sum()),
                     "log10(largest N2 / smallest N2): median, 84 %, largest": pct(spread2),
                     "log10(N3 at the record's start / N3 at the worst section): median, 84 %, largest": pct(0.5 * np.log10(t[f"h3_{ch}_worst"] / t[f"h3_{ch}_start"])),
                     "log10(N3 at the record's start / N3 at the typical section): 16 %, median, 84 %": pct(0.5 * np.log10(t[f"h3_{ch}_typ"] / t[f"h3_{ch}_start"]), (16, 50, 84))}
        e["log10(N3 stored / N3 at the record's start in the chart of the neighbour draw): 16 %, median, 84 %"] = pct(np.log10(t.N3 / t.N3_norm_start), (16, 50, 84))
        e["log10(N3 stored / N3_worst): 16 %, median, 84 %"] = pct(np.log10(t.N3 / t.N3_worst), (16, 50, 84))
        e["log10(N3 stored / N3_typ): 16 %, median, 84 %"] = pct(np.log10(t.N3 / t.N3_typ), (16, 50, 84))
        sp[s] = e
    A["all orbits, 16 sections"] = sp
    # 8 sections (every second) against 16; 64 against 16 where computed; and the four interleaved
    # 16-section grids of the 64 (the registered grid moved along the orbit by 1/64, 2/64, 3/64 of
    # the stretched period: what the starting phase of the record does to the orbit-level forms)
    def forms(z, sl):
        ok = VC.reliable_sections(z["norm_tau"][sl], z["default_tau"][0], z["norm_omega"][sl], z["omega_stored"])
        h, w = z["norm_h3"][sl][ok], z["wsec"][sl][ok]
        if len(h) < 2:
            return math.nan, math.nan
        return h.max() ** -0.5, CL.weighted_median(h, w) ** -0.5       # without kappa: it cancels in every ratio

    for s in CL.ALL_SETS:
        d8w, d8t, d64w, d64t, shw, sht = [], [], [], [], [], []
        for _, r in tab[tab["set"] == s].iterrows():
            z = CL.load_section_file(s, r.id)
            w16, t16 = forms(z, slice(None))
            w8, t8 = forms(z, slice(0, None, 2))
            d8w.append(math.log10(w8 / w16)); d8t.append(math.log10(t8 / t16))
            p64 = CL.OUT / "sections64" / f"{s}__{CL.safe_name(r.id)}.npz"
            if p64.exists():
                z64 = dict(np.load(p64))
                w64, t64 = forms(z64, slice(None))
                d64w.append(math.log10(w16 / w64)); d64t.append(math.log10(t16 / t64))
                sub = [forms(z64, slice(j, None, 4)) for j in range(4)]
                shw.append(math.log10(max(x[0] for x in sub) / min(x[0] for x in sub)))
                sht.append(math.log10(max(x[1] for x in sub) / min(x[1] for x in sub)))
        e = {"N3_worst, 8 sections / 16 sections, log10: median, 84 %, largest": pct(d8w),
             "N3_typ, 8 / 16, |log10|: median, 84 %, largest": pct(np.abs(d8t)),
             "orbits with 64 sections": len(d64w)}
        if d64w:
            e.update({"N3_worst, 16 sections / 64 sections, log10: median, 84 %, largest": pct(d64w),
                      "N3_typ, 16 / 64, |log10|: median, 84 %, largest": pct(np.abs(d64t)),
                      "N3_worst differs by more than 10 % between 16 and 64 sections (orbits)": int((np.array(d64w) > math.log10(1.1)).sum()),
                      "N3_typ differs by more than 10 % between 16 and 64 sections (orbits)": int((np.abs(d64t) > math.log10(1.1)).sum()),
                      "N3_worst over the four interleaved 16-section grids, log10(largest / smallest): median, 84 %, largest": pct(shw),
                      "N3_typ over the four interleaved grids, log10(largest / smallest): median, 84 %, largest": pct(sht),
                      "N3_worst changes by more than 10 % with the position of the grid (orbits)": int((np.array(shw) > math.log10(1.1)).sum()),
                      "N3_typ changes by more than 10 % with the position of the grid (orbits)": int((np.array(sht) > math.log10(1.1)).sum())})
        A.setdefault("number of sections", {})[s] = e
    out["a_starting_phase"] = A

    # ------------------------------------------------------------------ b: tolerance
    B = {}
    for s in CL.ALL_SETS:
        t = tab[tab["set"] == s]
        B[s] = {ch: {"h3_max, relative difference between tolerances 1e-15 and 1e-18: median, 84 %, largest": pct(t[f"h3_{ch}_tol15_rel"]),
                     "h2_max: median, 84 %, largest": pct(t[f"h2_{ch}_tol15_rel"]),
                     "orbits above 1 % (h3_max)": int((t[f"h3_{ch}_tol15_rel"] > 0.01).sum())} for ch in ("default", "norm")}
    out["b_tolerance"] = B

    # ------------------------------------------------------------------ c: normalisation, numbering, units
    Cc = {"mode vectors (six orbits)": [{"set": e["set"], "id": e["id"], **(e["normalisation"] or {})} for e in six]}
    ch_rows = [r for r in raw["rows"] if r["kind"] == "chart"]
    per = {}
    for s in CL.ALL_SETS:
        rr = [r for r in ch_rows if r["set"] == s]
        e = {"orbits": len(rr)}
        for chg in (list(rr[0]["changes"]) if rr else []):
            for ch in ("default", "norm"):
                v3 = np.array([abs(math.log10(r["changes"][chg][ch]["h3 ratio"])) for r in rr])
                v2 = np.array([abs(math.log10(r["changes"][chg][ch]["h2 ratio"])) for r in rr])
                e.setdefault(chg, {})[ch] = {"|log10| of the factor on N3: median, 84 %, largest": pct(0.5 * v3),
                                             "|log10| of the factor on N2: median, 84 %, largest": pct(v2),
                                             "orbits where N3 changes by more than 10 %": int((0.5 * v3 > math.log10(1.1)).sum())}
        per[s] = e
    Cc["numbering of the bodies and units, by set"] = per
    out["c_normalisation"] = Cc

    # ------------------------------------------------------------------ d: covers
    Dd = {}
    prim_div = {}
    for s in ("R3", "pilot1"):
        rr = [r for r in raw["rows"] if r["kind"] == "prim" and r["set"] == s]
        if not rr:
            continue
        e = {"orbits": len(rr), "K": sorted({r["K"] for r in rr})}
        for ch in ("default", "norm"):
            d3 = np.array([abs(r["record"][ch]["h3"] / r["primitive"][ch]["h3"] - 1) for r in rr])
            d2 = np.array([abs(r["record"][ch]["h2"] / r["primitive"][ch]["h2"] - 1) for r in rr])
            same = 0
            for r in rr:
                perm, sg = mode_map(r["record"][ch]["omega"], r["primitive"][ch]["omega"], r["K"])
                same += int(k_to_record(r["primitive"][ch]["k3"], perm, sg) == list(r["record"][ch]["k3"]))
            mdr = np.array([min(r["record"][ch]["cub_div"]) for r in rr])
            mdp = np.array([min(r["primitive"][ch]["cub_div"]) for r in rr])
            dar = np.array([r["record"][ch]["div3"] for r in rr])
            dap = np.array([r["primitive"][ch]["div3"] for r in rr])
            e[ch] = {"h3_max of the record / of one circuit - 1: median, 84 %, largest": pct(d3), "h2_max: median, 84 %, largest": pct(d2),
                     "same resonance vector gives h3_max": same,
                     "smallest cubic divisor, record: smallest, median": [float(mdr.min()), float(np.median(mdr))],
                     "smallest cubic divisor, one circuit: smallest, median": [float(mdp.min()), float(np.median(mdp))],
                     "divisor of the term that gives h3_max, record: smallest, median": [float(dar.min()), float(np.median(dar))],
                     "the same, one circuit: smallest, median": [float(dap.min()), float(np.median(dap))]}
        worst_tau, labels = 0.0, set()
        for r in rr:
            perm, sg = mode_map(r["record"]["norm"]["omega"], r["primitive"]["norm"]["omega"], r["K"])
            labels.add((tuple(perm), tuple(sg)))
            t1 = np.array(r["primitive"]["norm"]["tau"])[np.ix_(perm, perm)] * np.outer(sg, sg) * r["K"]
            worst_tau = max(worst_tau, float(np.abs(np.array(r["record"]["norm"]["tau"]) - t1).max() / np.abs(t1).max()))
        e["twist matrix, record against K x one circuit (modes matched): largest relative difference"] = worst_tau
        e["labelling of the record's modes against one circuit (order, conjugation): cases"] = [list(map(list, x)) for x in sorted(labels)]
        Dd[s] = e
        if s == "R3":
            prim_div = {r["id"]: r for r in rr}
    out["d_covers"] = Dd

    # ------------------------------------------------------------------ e: small divisors
    Ee = {}
    for ch, tag in (("default", "start"), ("norm", "worst")):
        blk = {}
        for s in CL.ALL_SETS:
            t = tab[tab["set"] == s].copy()
            div = t[f"div3_{ch}_{tag}"].to_numpy().copy()
            ismin = t[f"is_min_divisor_{ch}_{tag}"].to_numpy().copy()
            kv = list(t[f"k3_{ch}_{tag}"])
            if s == "R3":
                # a record of three circuits: its own divisors 2 |sin(pi K k . omega')| are not those of the
                # orbit. The vector of h3_max is relabelled to one circuit and the divisors are those of one circuit.
                for i, oid in enumerate(t.id):
                    r = prim_div[oid]
                    om1 = r["primitive"][ch]["omega"]
                    perm, sg = mode_map(r["record"][ch]["omega"], om1, r["K"])
                    krec = [int(x) for x in kv[i].split(",")]
                    cands = [k for k in CL.K_CUB if k_to_record(list(k), perm, sg) == krec]
                    assert len(cands) == 1
                    k1 = cands[0]
                    alld = [2 * abs(math.sin(math.pi * (k[0] * om1[0] + k[1] * om1[1]))) for k in CL.K_CUB]
                    div[i] = 2 * abs(math.sin(math.pi * (k1[0] * om1[0] + k1[1] * om1[1])))
                    ismin[i] = bool(abs(div[i] - min(alld)) < 1e-12)
                    kv[i] = "%d,%d" % k1
            kv = pd.Series(kv)
            ru = t[f"runner_up_ratio_{ch}_{tag}"].to_numpy()
            blk[s] = {"orbits": int(len(t)), "resonance vector that gives h3_max (count)": {k: int(v) for k, v in kv.value_counts().items()},
                      "order 2 / order 4": [int(sum(1 for k in kv if sum(abs(int(x)) for x in k.split(",")) == 2)),
                                            int(sum(1 for k in kv if sum(abs(int(x)) for x in k.split(",")) == 4))],
                      "it is the vector with the smallest divisor": int(ismin.sum()),
                      "divisor of that term: 16 %, median, 84 %": pct(div, (16, 50, 84)),
                      "divisor below 0.5 (within 0.08 turns of the line)": int((div < 0.5).sum()), "below 0.1 (within 0.016 turns)": int((div < 0.1).sum()),
                      "that vector exceeds every other vector by more than a factor 2": int((ru > 2).sum()),
                      "set by one small divisor (divisor below 0.5 and factor above 2)": int(((div < 0.5) & (ru > 2)).sum()),
                      "divisors for one circuit (R3)": bool(s == "R3")}
        Ee["stored N3 (default chart, record's start)" if ch == "default" else "N3_worst (chart of the neighbour draw, worst section)"] = blk
    # the Lagrange set: is N a restatement of "the slow angle is small"?
    L = tab[tab["set"] == "lagrange"]
    r50 = L.rho50.to_numpy()
    lag = {}
    ctrl = {"omega_1": ["omega_1"], "omega_1 and omega_2": ["omega_1", "omega_2"], "omega_1, m2 and m3": ["omega_1", "m2", "m3"],
            "omega_1, omega_2, m2 and m3": ["omega_1", "omega_2", "m2", "m3"], "beta, q and e": ["beta", "q", "e"], "rho_geo": ["rho_geo"],
            "E_perp": ["E_perp"], "kappa_exact": ["kappa_exact"]}
    rng = np.random.default_rng([CL.SEED, 4])
    boots = [rng.integers(0, len(L), len(L)) for _ in range(1000)]
    for f in FORMS + ("inv_E_perp", "rho_geo"):
        Nv = (1.0 / L.E_perp.to_numpy()) if f == "inv_E_perp" else L[f].to_numpy()
        e = {"rank correlation with rho_50": V.spearman(r50, Nv), "rank correlation with omega_1": V.spearman(Nv, L.omega_1), "with omega_2": V.spearman(Nv, L.omega_2),
             "with m2 + m3": V.spearman(Nv, L.m2 + L.m3), "with kappa_exact": V.spearman(Nv, L.kappa_exact), "with beta": V.spearman(Nv, L.beta), "with e": V.spearman(Nv, L.e)}
        for name, cols in ctrl.items():
            if f in cols or (f == "inv_E_perp" and cols == ["E_perp"]):
                continue
            Z = L[cols].to_numpy()
            ps = [V.partial_spearman(r50[b], Nv[b], Z[b]) for b in boots]
            e["rank correlation with rho_50 after removing " + name] = V.partial_spearman(r50, Nv, Z)
            e["the same, 95 % interval over 1,000 resamples: " + name] = [float(np.nanpercentile(ps, 2.5)), float(np.nanpercentile(ps, 97.5))]
        # how much of log N the angles and the masses explain
        y = np.log10(Nv)
        for label, cols in (("log10 omega_1", ["omega_1"]), ("log10 omega_1, log10 omega_2", ["omega_1", "omega_2"]),
                            ("log10 omega_1, log10 m2, log10 m3", ["omega_1", "m2", "m3"]), ("log10 kappa_exact", ["kappa_exact"])):
            X = np.column_stack([np.ones(len(L))] + [np.log10(L[c].to_numpy()) for c in cols])
            b = np.linalg.lstsq(X, y, rcond=None)[0]
            e["share of the variance of log10 N explained by " + label] = float(1 - (y - X @ b).var() / y.var())
        lag[f] = e
    # the divisor alone and the numerator alone (stored N3)
    for ch, tag, key in (("default", "start", "stored N3"), ("norm", "worst", "N3_worst")):
        num = 1.0 / np.sqrt(L[f"numerator_max_{ch}_{tag}"] * L.kappa_exact)
        dv = L[f"div3_{ch}_{tag}"].to_numpy()
        base = L["N3" if ch == "default" else "N3_worst"].to_numpy()
        lag[key + ": parts"] = {"rank correlation of N with the divisor of its term": V.spearman(base, dv),
                                "rank correlation of rho_50 with that divisor": V.spearman(r50, dv),
                                "rank correlation of rho_50 with N computed without the divisors (largest numerator)": V.spearman(r50, num),
                                "rank correlation of rho_50 with 1 / sqrt(kappa_exact) alone": V.spearman(r50, 1 / np.sqrt(L.kappa_exact)),
                                "rank correlation of rho_50 with 1 / sqrt(h3_max) alone": V.spearman(r50, base * np.sqrt(L.kappa_exact))}
    Ee["Lagrange set"] = lag
    # the lines that rho_geo already counts
    dc = {}
    for s in CL.ALL_SETS:
        t = tab[(tab["set"] == s) & tab.N3_worst.notna()]
        ok = (t.code == 0).to_numpy()
        e = {"orbits": int(len(t)), "rank correlation of stored N3 with rho_geo": V.spearman(t.N3, t.rho_geo),
             "rank correlation of N3_worst with rho_geo": V.spearman(t.N3_worst, t.rho_geo),
             "rank correlation of N3_typ with rho_geo": V.spearman(t.N3_typ, t.rho_geo)}
        if ok.sum() > 5:
            tt = t[ok]
            for f in ("N3", "N3_worst", "N3_typ", "N3x_typ"):
                e[f"rank correlation of rho_50 with {f} (radius inside the ladder)"] = V.spearman(tt.rho50, tt[f])
                e[f"rank correlation of rho_50 with {f} after removing rho_geo"] = V.partial_spearman(tt.rho50.to_numpy(), tt[f].to_numpy(), tt[["rho_geo"]].to_numpy())
            e["rank correlation of rho_50 with rho_geo (radius inside the ladder)"] = V.spearman(tt.rho50, tt.rho_geo)
        dc[s] = e
    # the form added after the scores: what leaving out the nearest line changes
    px = {}
    for s in CL.ALL_SETS:
        t = tab[(tab["set"] == s) & tab.N3_worst.notna()]
        rw, rt = np.log10(t.N3x_worst / t.N3_worst), np.log10(t.N3x_typ / t.N3_typ)
        px[s] = {"orbits": int(len(t)), "orbits where N3_worst changes": int((rw > 1e-9).sum()), "orbits where it grows by more than a factor 2": int((rw > math.log10(2)).sum()),
                 "N3x_worst / N3_worst: median, 84 %, largest": [float(10 ** x) for x in pct(rw)],
                 "orbits where N3_typ changes": int((rt > 1e-9).sum()), "N3x_typ / N3_typ: median, 84 %, largest": [float(10 ** x) for x in pct(rt)],
                 "divisor of the nearest line: 16 %, median, 84 %": pct(t.nearest_line_divisor, (16, 50, 84)),
                 "vectors left out: median": float(t.nearest_line_vectors_left_out.median())}
    Ee["nearest line left out (form added after the scores)"] = px
    Lm = L.rho_geo_main_line.astype(str)
    same = 0
    for k3, ml in zip(L.k3_default_start, Lm):
        nums = [int(x) for x in __import__("re").findall(r"-?\d+", ml)][:2]
        if len(nums) == 2:
            a = tuple(int(x) for x in k3.split(","))
            g = math.gcd(abs(a[0]), abs(a[1])) or 1
            red = (a[0] // g, a[1] // g)
            mg = math.gcd(abs(nums[0]), abs(nums[1])) or 1
            mred = (nums[0] // mg, nums[1] // mg)
            if mred[0] < 0 or (mred[0] == 0 and mred[1] < 0):
                mred = (-mred[0], -mred[1])
            same += int(red == mred)
    dc["lagrange"]["orbits where the vector of h3_max (reduced) is the vector of the main line of rho_geo"] = same
    dc["lagrange"]["format of rho_geo_main_line (example)"] = str(Lm.iloc[0])
    Ee["lines counted by rho_geo"] = dc
    out["e_divisors"] = Ee
    CL.write_json(CL.OUT / "definition.json", out)

    # console summary
    print("a. N3 along the orbit, log10(largest / smallest) over 16 sections: median, 84 %, largest")
    for s in CL.ALL_SETS:
        e = sp[s]
        print("  %-9s default chart %s   chart of the neighbour draw %s" % (
            s, " ".join("%.2f" % x for x in e["default"]["log10(largest N3 / smallest N3) over 16 sections: median, 84 %, largest"]),
            " ".join("%.2f" % x for x in e["norm"]["log10(largest N3 / smallest N3) over 16 sections: median, 84 %, largest"])))
    print("c. numbering of the bodies, |log10| of the factor on N3 (largest): default chart / chart of the neighbour draw")
    for s in CL.ALL_SETS:
        e = per[s]
        for chg in e:
            if chg.startswith("bodies"):
                print("  %-9s %-26s %.3f / %.1e" % (s, chg, e[chg]["default"]["|log10| of the factor on N3: median, 84 %, largest"][2],
                                                  e[chg]["norm"]["|log10| of the factor on N3: median, 84 %, largest"][2]))
    print("d. covers:", json.dumps({s: {ch: Dd[s][ch]["h3_max of the record / of one circuit - 1: median, 84 %, largest"] for ch in ("default", "norm")} for s in Dd}))
    print("e. Lagrange: rank correlation with rho_50, and after removing omega_1, m2, m3")
    for f in FORMS + ("inv_E_perp", "rho_geo"):
        print("  %-14s %+.2f  %+.2f" % (f, lag[f]["rank correlation with rho_50"], lag[f].get("rank correlation with rho_50 after removing omega_1, m2 and m3", math.nan)))


if __name__ == "__main__":
    main()
